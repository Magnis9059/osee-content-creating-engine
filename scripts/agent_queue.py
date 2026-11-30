"""
Helper CLI untuk Antigravity memproses antrean WAITING_AGENT / PAUSED_QUOTA dari luar web.
Penggunaan:
  python scripts/agent_queue.py list
  python scripts/agent_queue.py complete --job-id <id> --json-file <path_hasil.json>
"""
import os
import sys
import json
import argparse
import datetime

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from engine.config import get_workspace
from engine.database import list_quota_queue, get_recent_topics, save_draft, update_quota_job
from engine.calendar_scanner import get_upcoming_schedule_slots
from engine.content_generator import generate_image_prompt


def cmd_list():
    jobs = [
        j for j in list_quota_queue()
        if j.get("status") in ("WAITING_AGENT", "PAUSED_QUOTA")
    ]
    out = []
    for j in jobs:
        ws = get_workspace(j["workspace"]) or {}
        out.append({
            "job": j,
            "workspace_name": ws.get("name", j["workspace"]),
            "workspace_niche": ws.get("niche", ""),
            "contact": ws.get("contact", {}),
            "recent_topics": get_recent_topics(j["workspace"], limit=15),
        })
    print(json.dumps(out, indent=2, ensure_ascii=False))


def cmd_complete(job_id: str, json_file: str):
    jobs = list_quota_queue()
    target = next((j for j in jobs if j["id"] == job_id), None)
    if not target:
        raise SystemExit(f"Job tidak ditemukan: {job_id}")

    with open(json_file, "r", encoding="utf-8") as f:
        data = json.load(f)

    ws_key = target["workspace"]
    ws = get_workspace(ws_key) or {}
    contact = ws.get("contact") or {}

    content_data = {
        "workspace": ws_key,
        "keyword": target["payload"].get("custom_keyword", ""),
        "topic": data["topic"],
        "headline": data["headline"],
        "subheadline": data["subheadline"],
        "bullet_points": data["bullet_points"][:4],
        "cta": data["cta"],
        "wa": contact.get("wa", ""),
        "web": contact.get("web", ""),
        "ig": contact.get("ig", ""),
        "hashtags": data.get("hashtags", ""),
    }

    upcoming_slots = get_upcoming_schedule_slots(ws_key, days_ahead=7)
    rec_slot = upcoming_slots[0] if upcoming_slots else None

    draft = {
        "id": f"item_{int(datetime.datetime.now().timestamp() * 1000)}",
        "workspace": ws_key,
        "created_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "keyword": content_data["keyword"],
        "content_data": content_data,
        "caption": data["caption"],
        "image_prompt": generate_image_prompt(ws_key, content_data),
        "image_path": None,
        "image_url": None,
        "recommended_schedule": {
            "wib_str": rec_slot["wib_str"],
            "iso_utc": rec_slot["iso_utc"],
        } if rec_slot else None,
        "status": "DRAFT_READY",
        "generation_source": "antigravity-agent",
    }

    save_draft(draft)
    update_quota_job(job_id, "COMPLETED", "")
    print(json.dumps({"success": True, "draft_id": draft["id"], "job_id": job_id}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list")
    p_comp = sub.add_parser("complete")
    p_comp.add_argument("--job-id", required=True)
    p_comp.add_argument("--json-file", required=True)

    args = parser.parse_args()
    if args.cmd == "list":
        cmd_list()
    elif args.cmd == "complete":
        cmd_complete(args.job_id, args.json_file)
