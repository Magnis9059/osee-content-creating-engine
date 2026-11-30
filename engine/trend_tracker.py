import json
import datetime
import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET
from .config import get_workspace, get_workspaces, GEMINI_API_KEY, PREFERRED_IMAGE_MODEL
from .database import get_workspace_trends_cache, save_workspace_trends_cache


def _build_queries_for_workspace(ws: dict) -> list[str]:
    queries = ws.get("trend_queries") or []
    if queries:
        return [q.strip() for q in queries if q and q.strip()]
    niche = ws.get("niche", "")
    parts = [p.strip() for p in niche.split(",") if p.strip()]
    return parts[:3] if parts else [ws.get("name", "bisnis indonesia")]


def fetch_workspace_niche_news(ws: dict) -> list[dict]:
    """Mengambil berita terkini dari Google News RSS khusus berdasarkan query niche workspace."""
    queries = _build_queries_for_workspace(ws)
    items = []
    seen_titles = set()

    for q in queries[:4]:
        encoded_q = urllib.parse.quote(q)
        url = f"https://news.google.com/rss/search?q={encoded_q}&hl=id&gl=ID&ceid=ID:id"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
        try:
            xml_content = urllib.request.urlopen(req, timeout=8).read()
            root = ET.fromstring(xml_content)
            for item in root.findall(".//item")[:5]:
                title_el = item.find("title")
                pub_el = item.find("pubDate")
                title = title_el.text.strip() if (title_el is not None and title_el.text) else ""
                clean_title = title.split(" - ")[0].strip() if " - " in title else title.strip()
                pub_date = pub_el.text.strip() if (pub_el is not None and pub_el.text) else ""
                if clean_title and clean_title.lower() not in seen_titles:
                    seen_titles.add(clean_title.lower())
                    items.append({
                        "topic": clean_title,
                        "query": q,
                        "platform": "Google News Niche",
                        "pub_date": pub_date or datetime.datetime.now().strftime("%Y-%m-%d"),
                    })
        except Exception as e:
            print(f"[trend_tracker] Error fetch Google News for '{q}': {e}")

    return items


def _local_keyword_filter(ws: dict, raw_news: list[dict]) -> list[dict]:
    """Fallback filter lokal berbasis kata kunci niche (tanpa memaksakan berita gosip/cuaca)."""
    niche_tokens = set()
    for src in [ws.get("niche", "")] + _build_queries_for_workspace(ws):
        for tok in src.lower().replace("(", " ").replace(")", " ").replace(",", " ").replace("&", " ").split():
            if len(tok) >= 3:
                niche_tokens.add(tok)

    matched = []
    for item in raw_news:
        title_lower = item["topic"].lower()
        hits = sum(1 for tok in niche_tokens if tok in title_lower)
        if hits >= 1:
            matched.append({
                "trend": item["topic"],
                "platform": item.get("platform", "Google News Niche"),
                "angle": f"Kaitkan topik '{item['topic'][:60]}' dengan solusi {ws['name']}",
                "badge": f"Relevan ({item.get('query', 'Niche')})",
                "suggested_keyword": item["topic"],
                "suggested_headline": item["topic"][:36].upper(),
                "suggested_subheadline": f"Insight terbaru seputar {item.get('query', ws['name'])}",
                "cta": f"Pelajari selengkapnya di {ws.get('contact', {}).get('web', ws['name'])}!",
                "relevance_score": min(10, 6 + hits),
            })
    return matched[:5]


def filter_and_map_trends_with_ai(ws: dict, raw_news: list[dict]) -> tuple[list[dict], str]:
    """
    Menyaring berita agar HANYA yang relevan dengan niche workspace yang masuk,
    lalu mengubahnya menjadi angle konten siap pakai via Gemini.
    """
    if not raw_news:
        return [], "empty"

    if not GEMINI_API_KEY:
        return _local_keyword_filter(ws, raw_news), "local_filter"

    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=GEMINI_API_KEY)
        headlines_text = "\n".join([f"- {it['topic']}" for it in raw_news[:20]])
        web = (ws.get("contact") or {}).get("web") or ws["name"]

        prompt = f"""Kamu adalah kurator tren konten untuk brand "{ws['name']}".
Niche Brand: {ws['niche']}

Berikut daftar berita mentah:
{headlines_text}

TUGAS:
1. Saring HANYA berita yang benar-benar relevan dengan niche brand di atas (beri skor relevansi 1-10, BUANG yang < 7 seperti gosip, kriminal, cuaca, atau berita umum yang tidak nyambung).
2. Pilih maksimal 5 berita paling relevan dan ubah menjadi angle konten siap pakai.
Kembalikan HANYA JSON array valid berisi objek dengan key:
[
  {{
    "trend": "Judul berita singkat",
    "platform": "Google News Niche",
    "angle": "1 kalimat angle konten spesifik untuk {ws['name']}",
    "badge": "Label 2-3 kata",
    "suggested_keyword": "Keyword singkat untuk form generate",
    "suggested_headline": "HEADLINE KAPITAL MAKS 5 KATA",
    "suggested_subheadline": "Subheadline 1 kalimat",
    "cta": "CTA singkat menyebut {web}",
    "relevance_score": 8
  }}
]
Jika tidak ada berita yang relevan (>= 7), kembalikan array kosong []."""

        resp = client.models.generate_content(
            model=PREFERRED_IMAGE_MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                temperature=0.3,
            ),
        )
        angles = json.loads((resp.text or "[]").strip())
        if isinstance(angles, list):
            filtered = [a for a in angles if int(a.get("relevance_score", 8)) >= 7]
            return filtered[:5], PREFERRED_IMAGE_MODEL
    except Exception as e:
        print(f"[trend_tracker] AI filter warning for {ws.get('slug', ws.get('name'))}: {e}")

    return _local_keyword_filter(ws, raw_news), "local_filter"


def get_workspace_trends(workspace_key: str, force_refresh: bool = False) -> dict:
    """Mengambil tren relevan khusus workspace dari cache SQLite (7 hari) atau refresh baru."""
    ws = get_workspace(workspace_key)
    if not ws:
        return {"workspace": workspace_key, "display_date": "-", "recommended_angles": [], "raw_news": [], "source": "none"}

    now = datetime.datetime.now()
    if not force_refresh:
        cached = get_workspace_trends_cache(workspace_key)
        if cached and cached.get("updated_at"):
            try:
                updated_at = datetime.datetime.fromisoformat(cached["updated_at"])
                if (now - updated_at).days < 7:
                    return cached
            except Exception:
                pass

    raw_news = fetch_workspace_niche_news(ws)
    angles, source = filter_and_map_trends_with_ai(ws, raw_news)

    result = {
        "workspace": workspace_key,
        "updated_at": now.isoformat(),
        "display_date": now.strftime("%d %b %Y %H:%M WIB"),
        "recommended_angles": angles,
        "raw_news": raw_news[:10],
        "source": source,
    }
    save_workspace_trends_cache(workspace_key, result)
    return result


def refresh_all_workspace_trends() -> dict:
    """Dipanggil oleh APScheduler mingguan untuk memperbarui tren semua workspace."""
    workspaces = get_workspaces()
    summary = {}
    for slug in workspaces:
        res = get_workspace_trends(slug, force_refresh=True)
        summary[slug] = len(res.get("recommended_angles", []))
    return summary


# Backward-compatible wrappers
def get_weekly_trending_data(force_refresh: bool = False, workspace_key: str = "osee.co.id") -> dict:
    data = get_workspace_trends(workspace_key, force_refresh=force_refresh)
    return {
        "updated_at": data.get("updated_at"),
        "display_date": data.get("display_date"),
        "total_trends": len(data.get("recommended_angles", [])),
        "raw_list": data.get("raw_news", []),
        "recommended_angles": data.get("recommended_angles", []),
        "source": data.get("source", ""),
    }


def map_trends_to_workspace_angles(workspace: str, trends_list=None) -> list:
    data = get_workspace_trends(workspace, force_refresh=False)
    return data.get("recommended_angles", [])
