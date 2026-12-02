import os
import re
import sys
import json
import shutil
import datetime
from typing import Optional
from fastapi import FastAPI, Request, Form, UploadFile, File
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from apscheduler.schedulers.background import BackgroundScheduler

# Setup local app imports
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

from engine.config import (
    get_workspaces,
    get_workspace,
    DOWNLOADS_DIR,
    PREFERRED_IMAGE_MODEL,
    GEMINI_API_KEY,
    BASE_DIR,
)
from engine.database import (
    save_draft,
    get_draft,
    list_drafts,
    upsert_workspace,
    delete_workspace as db_delete_workspace,
    enqueue_quota_job,
    list_quota_queue,
    update_quota_job,
    delete_quota_job,
)
from engine.calendar_scanner import get_existing_scheduled_posts, get_upcoming_schedule_slots
from engine.holiday_scraper import get_indonesian_holidays, map_holidays_to_content_ideas
from engine.trend_tracker import get_workspace_trends, refresh_all_workspace_trends
from engine.content_generator import (
    generate_ai_content,
    QuotaExhaustedError,
    GeminiNotConfiguredError,
    get_next_quota_reset_wib,
)
from engine.image_pipeline import composite_post_image, composite_carousel_images, resolve_visual_base

app = FastAPI(title="OSEE Content Studio", description="Automated Content Engine for OSEE Brands")

static_dir = os.path.join(current_dir, "static")
os.makedirs(static_dir, exist_ok=True)
os.makedirs(DOWNLOADS_DIR, exist_ok=True)

templates = Jinja2Templates(directory=os.path.join(current_dir, "templates"))
app.mount("/static", StaticFiles(directory=static_dir), name="static")
app.mount("/outputs", StaticFiles(directory=DOWNLOADS_DIR), name="outputs")

scheduler = BackgroundScheduler()


def _create_draft_from_ai_result(workspace: str, keyword: str, ai_res: dict) -> dict:
    item_id = f"item_{int(datetime.datetime.now().timestamp() * 1000)}"
    upcoming_slots = get_upcoming_schedule_slots(workspace, days_ahead=7)
    recommended_slot = upcoming_slots[0] if upcoming_slots else None

    new_item = {
        "id": item_id,
        "workspace": workspace,
        "created_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "keyword": keyword,
        "content_data": ai_res["content_data"],
        "caption": ai_res["caption"],
        "image_prompt": ai_res["image_prompt"],
        "image_path": None,
        "image_url": None,
        "recommended_schedule": {
            "wib_str": recommended_slot["wib_str"],
            "iso_utc": recommended_slot["iso_utc"],
        } if recommended_slot else None,
        "status": "DRAFT_READY",
        "generation_source": ai_res.get("generation_source", PREFERRED_IMAGE_MODEL),
    }
    save_draft(new_item)
    return new_item


def process_quota_queue(target_job_id: Optional[str] = None, force: bool = False) -> dict:
    """Memproses antrean PAUSED_QUOTA (dan WAITING_AGENT saat manual force=True jika GEMINI_API_KEY sudah diisi)."""
    now = datetime.datetime.now()
    allowed_statuses = ("PAUSED_QUOTA", "WAITING_AGENT") if force else ("PAUSED_QUOTA",)
    jobs = [j for j in list_quota_queue() if j.get("status") in allowed_statuses]
    processed, failed, skipped = 0, 0, 0
    quota_hit, needs_agent = False, False

    for job in jobs:
        if target_job_id and job["id"] != target_job_id:
            continue
        if not force:
            try:
                resume_dt = datetime.datetime.strptime(job["resume_at_wib"], "%Y-%m-%d %H:%M:%S")
                if now < resume_dt:
                    skipped += 1
                    continue
            except Exception:
                pass

        update_quota_job(job["id"], "PROCESSING")
        payload = job["payload"]
        try:
            ai_res = generate_ai_content(
                workspace_key=job["workspace"],
                keyword=payload.get("custom_keyword", ""),
                manual_overrides=payload.get("manual_overrides", {}),
            )
            _create_draft_from_ai_result(job["workspace"], payload.get("custom_keyword", ""), ai_res)
            update_quota_job(job["id"], "COMPLETED", "")
            processed += 1
        except GeminiNotConfiguredError:
            update_quota_job(job["id"], "WAITING_AGENT", "Menunggu diproses oleh Antigravity (GEMINI_API_KEY kosong).")
            needs_agent = True
            break
        except QuotaExhaustedError as qe:
            next_reset = get_next_quota_reset_wib().strftime("%Y-%m-%d %H:%M:%S")
            update_quota_job(job["id"], "PAUSED_QUOTA", f"Kuota masih limit. Auto-resume: {next_reset} WIB ({qe})")
            quota_hit = True
            break
        except Exception as e:
            update_quota_job(job["id"], "FAILED", str(e))
            failed += 1

    return {"processed": processed, "failed": failed, "skipped": skipped, "quota_hit": quota_hit, "needs_agent": needs_agent}


@app.on_event("startup")
async def startup_event():
    if not scheduler.running:
        scheduler.add_job(
            refresh_all_workspace_trends,
            "interval",
            days=7,
            id="weekly_niche_trends",
            replace_existing=True,
        )
        scheduler.add_job(
            process_quota_queue,
            "interval",
            minutes=10,
            id="quota_queue_auto_resume",
            replace_existing=True,
        )
        scheduler.start()
        print("[APScheduler] Started weekly_niche_trends (7d) & quota_queue_auto_resume (10m).", flush=True)


@app.on_event("shutdown")
async def shutdown_event():
    if scheduler.running:
        scheduler.shutdown(wait=False)


@app.get("/health")
async def health_check():
    return {
        "status": "ok",
        "app": "OSEE Content Studio",
        "scheduler_active": scheduler.running,
        "gemini_configured": bool(GEMINI_API_KEY),
        "locked_model": PREFERRED_IMAGE_MODEL,
    }


@app.get("/", response_class=HTMLResponse)
async def dashboard(request: Request, ws: str = "osee.co.id"):
    workspaces = get_workspaces()
    if ws not in workspaces and workspaces:
        ws = next(iter(workspaces.keys()))

    current_ws = workspaces[ws]
    now = datetime.datetime.now()
    target_year, target_month = now.year, now.month

    holidays = get_indonesian_holidays(target_year, target_month)
    holiday_angles = map_holidays_to_content_ideas(ws, holidays)

    ws_trends = get_workspace_trends(ws, force_refresh=False)
    trending_angles = ws_trends.get("recommended_angles", [])

    scheduled_posts = []
    try:
        scheduled_posts = get_existing_scheduled_posts(ws)
    except Exception as e:
        print(f"Aidelly fetch warning: {e}")

    history = list_drafts(workspace=ws, limit=15)
    paused_queue = [
        j for j in list_quota_queue()
        if j.get("status") in ("PAUSED_QUOTA", "WAITING_AGENT")
    ]

    context = {
        "request": request,
        "workspaces": workspaces,
        "selected_ws": ws,
        "current_ws": current_ws,
        "holidays": holidays,
        "holiday_angles": holiday_angles,
        "weekly_trends": ws_trends,
        "trending_angles": trending_angles,
        "scheduled_posts": scheduled_posts[:20],
        "history": history,
        "paused_queue": paused_queue,
        "target_year": target_year,
        "target_month": target_month,
        "preferred_model": PREFERRED_IMAGE_MODEL,
        "gemini_configured": bool(GEMINI_API_KEY),
    }
    return templates.TemplateResponse(request=request, name="index.html", context=context)


# ==============================================================================
# WORKSPACE MANAGEMENT API
# ==============================================================================

@app.get("/api/workspaces")
async def api_list_workspaces():
    return JSONResponse({"success": True, "workspaces": get_workspaces()})


@app.post("/api/workspaces")
async def api_create_workspace(
    name: str = Form(...),
    niche: str = Form(...),
    aidelly_workspace_id: str = Form(...),
    instagram_account_id: str = Form(""),
    facebook_account_id: str = Form(""),
    trend_queries: str = Form(""),
    schedule_days: str = Form("0,2,4"),
    schedule_hour: int = Form(10),
    banner_bg: str = Form("#00A884"),
    design_style: str = Form("auto"),
    post_format: str = Form("single"),
    slide_count: int = Form(4),
    aspect_ratio: str = Form("4:5"),
    logo_position: str = Form("top-left"),
    logo_height: int = Form(48),
    show_banner: str = Form("true"),
    wa: str = Form(""),
    web: str = Form(""),
    ig: str = Form(""),
    logo_file: Optional[UploadFile] = File(None),
):
    slug = re.sub(r"[^a-z0-9\-]+", "-", name.strip().lower()).strip("-")
    if not slug:
        return JSONResponse({"error": "Nama workspace tidak valid"}, status_code=400)

    accounts = {}
    if instagram_account_id.strip():
        accounts["instagram"] = instagram_account_id.strip()
    if facebook_account_id.strip():
        accounts["facebook"] = facebook_account_id.strip()

    queries_list = [q.strip() for q in trend_queries.split(",") if q.strip()]
    if not queries_list:
        queries_list = [p.strip() for p in niche.split(",") if p.strip()][:3]

    days_list = []
    for d in schedule_days.split(","):
        d = d.strip()
        if d.isdigit() and 0 <= int(d) <= 6:
            days_list.append({"day_of_week": int(d), "hour": int(schedule_hour), "minute": 0})
    if not days_list:
        days_list = [{"day_of_week": 0, "hour": 10, "minute": 0}, {"day_of_week": 3, "hour": 10, "minute": 0}]

    custom_logo_path = None
    if logo_file and logo_file.filename:
        logos_dir = os.path.join(BASE_DIR, "assets", "logos")
        os.makedirs(logos_dir, exist_ok=True)
        ext = os.path.splitext(logo_file.filename)[1] or ".png"
        custom_logo_path = os.path.join(logos_dir, f"custom_{slug}{ext}")
        with open(custom_logo_path, "wb") as f:
            shutil.copyfileobj(logo_file.file, f)

    footer_parts = [p for p in [f"WA {wa.strip()}" if wa.strip() else "", web.strip(), ig.strip()] if p]
    footer_text = " | ".join(footer_parts) if footer_parts else name.strip()

    ws_data = {
        "id": aidelly_workspace_id.strip(),
        "name": name.strip(),
        "niche": niche.strip(),
        "trend_queries": queries_list,
        "target_monthly_posts": 16,
        "accounts": accounts,
        "contact": {"wa": wa.strip(), "web": web.strip(), "ig": ig.strip()},
        "visual": {
            "theme": f"Custom Banner ({banner_bg.strip()})",
            "banner_bg": banner_bg.strip() or "#00A884",
            "has_stamped_logos": False,
            "has_custom_banner": True,
            "show_banner": show_banner.lower() == "true",
            "design_style": design_style,
            "banner_height": 70,
            "footer_text": footer_text,
            "custom_logo_path": custom_logo_path,
            "post_format": post_format,
            "slide_count": slide_count,
            "aspect_ratio": aspect_ratio,
            "logo_position": logo_position,
            "logo_height": logo_height,
        },
        "schedule_slots": days_list,
        "locked_permanent": False,
    }
    upsert_workspace(slug, ws_data)
    return JSONResponse({"success": True, "slug": slug, "workspace": get_workspace(slug)})


@app.delete("/api/workspaces/{slug}")
async def api_delete_workspace(slug: str):
    if db_delete_workspace(slug):
        return JSONResponse({"success": True, "deleted": slug})
    return JSONResponse({"error": "Workspace tidak ditemukan atau bersifat permanen (locked)"}, status_code=400)


@app.post("/api/workspaces/{slug}/niche")
async def api_update_workspace_niche(
    slug: str,
    niche: str = Form(...),
    trend_queries: str = Form(""),
):
    ws = get_workspace(slug)
    if not ws:
        return JSONResponse({"error": "Workspace tidak ditemukan"}, status_code=404)

    queries_list = [q.strip() for q in trend_queries.split(",") if q.strip()]
    if not queries_list:
        queries_list = [p.strip() for p in niche.split(",") if p.strip()][:3]

    ws["niche"] = niche.strip()
    ws["trend_queries"] = queries_list
    upsert_workspace(slug, ws)

    # Refresh niche trends immediately with new queries
    trends_data = get_workspace_trends(slug, force_refresh=True)
    return JSONResponse({
        "success": True,
        "workspace": get_workspace(slug),
        "trends": trends_data,
        "recommended_angles": trends_data.get("recommended_angles", []),
    })


@app.post("/api/workspaces/{slug}/settings")
async def api_update_workspace_settings(
    slug: str,
    name: str = Form(...),
    niche: str = Form(...),
    trend_queries: str = Form(""),
    aidelly_workspace_id: str = Form(""),
    instagram_account_id: str = Form(""),
    facebook_account_id: str = Form(""),
    schedule_days: str = Form("0,2,4"),
    schedule_hour: int = Form(10),
    banner_bg: str = Form("#00A884"),
    design_style: str = Form("auto"),
    post_format: str = Form("single"),
    slide_count: int = Form(4),
    aspect_ratio: str = Form("4:5"),
    logo_position: str = Form("top-left"),
    logo_height: int = Form(48),
    show_banner: str = Form("true"),
    wa: str = Form(""),
    web: str = Form(""),
    ig: str = Form(""),
    logo_file: Optional[UploadFile] = File(None),
):
    ws = get_workspace(slug)
    if not ws:
        return JSONResponse({"error": "Workspace tidak ditemukan"}, status_code=404)

    queries_list = [q.strip() for q in trend_queries.split(",") if q.strip()]
    if not queries_list:
        queries_list = [p.strip() for p in niche.split(",") if p.strip()][:3]

    accounts = dict(ws.get("accounts") or {})
    if instagram_account_id.strip():
        accounts["instagram"] = instagram_account_id.strip()
    if facebook_account_id.strip():
        accounts["facebook"] = facebook_account_id.strip()

    days_list = []
    for d in schedule_days.split(","):
        d = d.strip()
        if d.isdigit() and 0 <= int(d) <= 6:
            days_list.append({"day_of_week": int(d), "hour": int(schedule_hour), "minute": 0})
    if days_list:
        ws["schedule_slots"] = days_list

    vis = dict(ws.get("visual") or {})
    if banner_bg.strip():
        vis["banner_bg"] = banner_bg.strip()
    vis["post_format"] = post_format
    vis["slide_count"] = slide_count
    vis["aspect_ratio"] = aspect_ratio
    vis["logo_position"] = logo_position
    vis["logo_height"] = logo_height
    vis["show_banner"] = show_banner.lower() == "true"
    vis["design_style"] = design_style

    if logo_file and logo_file.filename:
        logos_dir = os.path.join(BASE_DIR, "assets", "logos")
        os.makedirs(logos_dir, exist_ok=True)
        ext = os.path.splitext(logo_file.filename)[1] or ".png"
        custom_logo_path = os.path.join(logos_dir, f"custom_{slug}{ext}")
        with open(custom_logo_path, "wb") as f:
            shutil.copyfileobj(logo_file.file, f)
        vis["custom_logo_path"] = custom_logo_path

    footer_parts = [p for p in [f"WA {wa.strip()}" if wa.strip() else "", web.strip(), ig.strip()] if p]
    if footer_parts and not ws.get("locked_permanent"):
        vis["footer_text"] = " | ".join(footer_parts)

    ws["name"] = name.strip() or ws["name"]
    ws["niche"] = niche.strip()
    ws["trend_queries"] = queries_list
    if aidelly_workspace_id.strip():
        ws["id"] = aidelly_workspace_id.strip()
    ws["accounts"] = accounts
    ws["contact"] = {"wa": wa.strip(), "web": web.strip(), "ig": ig.strip()}
    ws["visual"] = vis

    upsert_workspace(slug, ws)
    trends_data = get_workspace_trends(slug, force_refresh=True)
    return JSONResponse({
        "success": True,
        "workspace": get_workspace(slug),
        "trends": trends_data,
        "recommended_angles": trends_data.get("recommended_angles", []),
    })


# ==============================================================================
# TRENDING & HOLIDAYS API
# ==============================================================================

@app.get("/api/trending")
async def api_trending(ws: str = "osee.co.id", refresh: bool = False):
    trends_data = get_workspace_trends(ws, force_refresh=refresh)
    return JSONResponse({
        "success": True,
        "workspace": ws,
        "trends": trends_data,
        "recommended_angles": trends_data.get("recommended_angles", []),
    })


@app.post("/api/trending/refresh")
async def api_refresh_trending(ws: str = "osee.co.id"):
    trends_data = get_workspace_trends(ws, force_refresh=True)
    return JSONResponse({
        "success": True,
        "workspace": ws,
        "updated_at": trends_data.get("display_date"),
        "total_trends": len(trends_data.get("recommended_angles", [])),
        "trends": trends_data,
        "recommended_angles": trends_data.get("recommended_angles", []),
    })


@app.get("/api/holidays")
async def api_holidays(year: int = None, month: int = None, ws: str = "osee.co.id"):
    now = datetime.datetime.now()
    y = year or now.year
    m = month or now.month
    hols = get_indonesian_holidays(y, m)
    angles = map_holidays_to_content_ideas(ws, hols)
    return JSONResponse({"year": y, "month": m, "holidays": hols, "recommended_angles": angles})


@app.get("/api/scheduled")
async def api_scheduled(ws: str):
    if not get_workspace(ws):
        return JSONResponse({"error": "Unknown workspace"}, status_code=400)
    try:
        posts = get_existing_scheduled_posts(ws)
        return JSONResponse({"workspace": ws, "count": len(posts), "posts": posts})
    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)


# ==============================================================================
# CONTENT GENERATION & QUOTA QUEUE API
# ==============================================================================

@app.post("/api/generate")
async def api_generate(
    workspace: str = Form(...),
    custom_keyword: str = Form(""),
    headline: str = Form(""),
    subheadline: str = Form(""),
    bullet1: str = Form(""),
    bullet2: str = Form(""),
    bullet3: str = Form(""),
    bullet4: str = Form(""),
    cta: str = Form(""),
):
    if not get_workspace(workspace):
        return JSONResponse({"error": "Unknown workspace"}, status_code=400)

    bullets = [b.strip() for b in [bullet1, bullet2, bullet3, bullet4] if b.strip()]
    manual_overrides = {
        "headline": headline.strip(),
        "subheadline": subheadline.strip(),
        "bullets": bullets,
        "cta": cta.strip(),
    }

    try:
        ai_res = generate_ai_content(
            workspace_key=workspace,
            keyword=custom_keyword.strip(),
            manual_overrides=manual_overrides,
        )
        new_item = _create_draft_from_ai_result(workspace, custom_keyword.strip(), ai_res)
        return JSONResponse({"success": True, "item": new_item})

    except QuotaExhaustedError as qe:
        reset_dt = get_next_quota_reset_wib()
        resume_str = reset_dt.strftime("%Y-%m-%d %H:%M:%S")
        job = {
            "id": f"qjob_{int(datetime.datetime.now().timestamp() * 1000)}",
            "workspace": workspace,
            "payload": {"custom_keyword": custom_keyword.strip(), "manual_overrides": manual_overrides},
            "status": "PAUSED_QUOTA",
            "preferred_model": PREFERRED_IMAGE_MODEL,
            "error_message": f"Kuota model {PREFERRED_IMAGE_MODEL} habis: {qe}",
            "resume_at_wib": resume_str,
        }
        enqueue_quota_job(job)
        return JSONResponse({
            "success": False,
            "quota_exhausted": True,
            "queue_job": job,
            "resume_at_wib": resume_str,
            "message": f"Strict Model Lock aktif: Kuota {PREFERRED_IMAGE_MODEL} habis. Request dimasukkan ke antrean PAUSED_QUOTA dan akan auto-resume pada {resume_str} WIB.",
        })

    except GeminiNotConfiguredError:
        job = {
            "id": f"qjob_{int(datetime.datetime.now().timestamp() * 1000)}",
            "workspace": workspace,
            "payload": {"custom_keyword": custom_keyword.strip(), "manual_overrides": manual_overrides},
            "status": "WAITING_AGENT",
            "preferred_model": "antigravity-agent",
            "error_message": "Menunggu diproses oleh Antigravity (GEMINI_API_KEY kosong).",
            "resume_at_wib": "-",
        }
        enqueue_quota_job(job)
        return JSONResponse({
            "success": False,
            "waiting_agent": True,
            "queue_job": job,
            "message": "GEMINI_API_KEY kosong. Request masuk ke antrean WAITING_AGENT — ketik 'proses antrean' di Antigravity untuk membuatkan kontennya.",
        })
    except Exception as e:
        return JSONResponse({"error": f"Gagal generate konten: {e}"}, status_code=500)


@app.get("/api/queue")
async def api_list_queue(ws: str = None):
    jobs = list_quota_queue(workspace=ws)
    return JSONResponse({"success": True, "jobs": jobs})


@app.post("/api/queue/resume")
async def api_resume_queue(job_id: str = Form("")):
    res = process_quota_queue(target_job_id=job_id.strip() or None, force=True)
    return JSONResponse({"success": True, "result": res})


@app.delete("/api/queue/{job_id}")
async def api_delete_queue(job_id: str):
    delete_quota_job(job_id)
    return JSONResponse({"success": True, "deleted": job_id})


@app.get("/api/draft/{item_id}")
async def api_get_draft(item_id: str):
    item = get_draft(item_id)
    if item:
        return JSONResponse({"success": True, "item": item})
    return JSONResponse({"error": "Draft not found"}, status_code=404)


def _render_draft_visuals(target_item: dict, ws_key: str) -> tuple[list[str], list[str]]:
    kw = target_item.get("keyword", "")
    content_data = target_item.get("content_data") or {}
    content_topic = content_data.get("topic", "")

    ws_items = list_drafts(workspace=ws_key, limit=50)
    item_ids = [it["id"] for it in ws_items]
    item_idx = item_ids.index(target_item["id"]) if target_item["id"] in item_ids else 0

    base_path, stamp_footer = resolve_visual_base(ws_key, keyword=kw, topic=content_topic, index=item_idx)
    ws = get_workspace(ws_key) or {}
    vis = ws.get("visual") or {}
    ctype = "toeic" if ws_key == "osee.co.id" else "toefl"

    if vis.get("post_format") == "carousel":
        prefix = f"{target_item['id']}_{ws_key.replace('.', '_')}"
        paths = composite_carousel_images(
            ws_key,
            base_path,
            content_data=content_data,
            output_prefix=prefix,
            content_type=ctype,
            stamp_footer=stamp_footer,
            style_index=item_idx,
        )
    else:
        out_filename = f"{target_item['id']}_{ws_key.replace('.', '_')}.jpg"
        paths = [
            composite_post_image(
                ws_key,
                base_path,
                content_type=ctype,
                stamp_footer=stamp_footer,
                output_filename=out_filename,
                content_data=content_data,
                style_index=item_idx,
            )
        ]
    urls = [f"/outputs/{os.path.basename(p)}" for p in paths]
    return paths, urls


@app.post("/api/generate-image")
async def api_generate_image(item_id: str = Form(...)):
    target_item = get_draft(item_id)
    if not target_item:
        return JSONResponse({"error": "Draft item not found"}, status_code=404)

    ws_key = target_item["workspace"]
    try:
        paths, urls = _render_draft_visuals(target_item, ws_key)
        target_item["image_path"] = paths[0]
        target_item["image_url"] = urls[0]
        target_item["image_paths"] = paths
        target_item["image_urls"] = urls
        target_item["content_data"]["_image_paths"] = paths
        target_item["content_data"]["_image_urls"] = urls
        target_item["status"] = "IMAGE_READY"
        save_draft(target_item)

        return JSONResponse({"success": True, "item_id": item_id, "image_url": urls[0], "image_urls": urls})
    except Exception as e:
        return JSONResponse({"error": f"Gagal composite image: {e}"}, status_code=500)


@app.post("/api/schedule-now")
async def api_schedule_now(item_id: str = Form(...)):
    target_item = get_draft(item_id)
    if not target_item:
        return JSONResponse({"error": "Draft not found"}, status_code=404)

    ws_key = target_item["workspace"]
    img_paths = (
        target_item.get("image_paths")
        or (target_item.get("content_data") or {}).get("_image_paths")
        or ([target_item["image_path"]] if target_item.get("image_path") else [])
    )
    if not img_paths or not all(os.path.exists(p) for p in img_paths):
        img_paths, urls = _render_draft_visuals(target_item, ws_key)
        target_item["image_path"] = img_paths[0]
        target_item["image_url"] = urls[0]
        target_item["image_paths"] = img_paths
        target_item["image_urls"] = urls
        target_item["content_data"]["_image_paths"] = img_paths
        target_item["content_data"]["_image_urls"] = urls

    rec_sched = target_item.get("recommended_schedule")
    if rec_sched and rec_sched.get("iso_utc"):
        iso_utc = rec_sched["iso_utc"]
        wib_str = rec_sched["wib_str"]
    else:
        slots = get_upcoming_schedule_slots(ws_key, days_ahead=7)
        slot = slots[0] if slots else None
        if not slot:
            now = datetime.datetime.now() + datetime.timedelta(days=1)
            iso_utc = now.strftime("%Y-%m-%dT10:00:00.000Z")
            wib_str = now.strftime("%A, %d %B %Y 17:00 WIB")
        else:
            iso_utc = slot["iso_utc"]
            wib_str = slot["wib_str"]

    from engine.aidelly_scheduler import schedule_post_to_all_workspace_accounts

    try:
        res = schedule_post_to_all_workspace_accounts(
            workspace_key=ws_key,
            text=target_item["caption"],
            media_path=img_paths,
            scheduled_at_iso_utc=iso_utc,
        )
        target_item["status"] = "SCHEDULED_ON_AIDELLY"
        target_item["scheduled_at"] = wib_str
        target_item["aidelly_res"] = res
        save_draft(target_item)

        return JSONResponse({"success": True, "scheduled_at": wib_str, "details": res})
    except Exception as e:
        return JSONResponse({"error": f"Gagal schedule ke Aidelly: {e}"}, status_code=500)


if __name__ == "__main__":
    import uvicorn

    port = int(os.environ.get("PORT", 8080))
    uvicorn.run("app:app", host="0.0.0.0", port=port, reload=False)
