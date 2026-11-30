import os
import json
import sqlite3
import datetime
from contextlib import contextmanager

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRAIN_DIR = os.environ.get('BRAIN_DIR', os.path.join(BASE_DIR, 'storage'))
os.makedirs(BRAIN_DIR, exist_ok=True)
DB_PATH = os.environ.get('DB_PATH', os.path.join(BRAIN_DIR, 'osee.db'))


@contextmanager
def get_conn():
    conn = sqlite3.connect(DB_PATH, timeout=15)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db(default_workspaces: dict, legacy_drafts_file: str = None):
    with get_conn() as conn:
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS workspaces (
                slug TEXT PRIMARY KEY,
                id TEXT NOT NULL,
                name TEXT NOT NULL,
                niche TEXT NOT NULL,
                trend_queries_json TEXT NOT NULL,
                target_monthly_posts INTEGER DEFAULT 16,
                accounts_json TEXT NOT NULL,
                visual_json TEXT NOT NULL,
                schedule_slots_json TEXT NOT NULL,
                contact_json TEXT NOT NULL,
                locked_permanent INTEGER DEFAULT 0,
                created_at TEXT NOT NULL
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS drafts (
                id TEXT PRIMARY KEY,
                workspace TEXT NOT NULL,
                created_at TEXT NOT NULL,
                keyword TEXT DEFAULT '',
                headline TEXT DEFAULT '',
                topic TEXT DEFAULT '',
                content_data_json TEXT NOT NULL,
                caption TEXT NOT NULL,
                image_prompt TEXT DEFAULT '',
                image_path TEXT,
                image_url TEXT,
                recommended_schedule_json TEXT,
                status TEXT NOT NULL,
                scheduled_at TEXT,
                aidelly_res_json TEXT,
                generation_source TEXT DEFAULT 'gemini'
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS quota_queue (
                id TEXT PRIMARY KEY,
                workspace TEXT NOT NULL,
                payload_json TEXT NOT NULL,
                status TEXT NOT NULL,
                preferred_model TEXT NOT NULL,
                error_message TEXT DEFAULT '',
                resume_at_wib TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS workspace_trends (
                workspace TEXT PRIMARY KEY,
                updated_at TEXT NOT NULL,
                display_date TEXT NOT NULL,
                angles_json TEXT NOT NULL,
                raw_news_json TEXT NOT NULL,
                source TEXT DEFAULT 'gemini'
            )
        """)

        # Seed default workspaces if table is empty
        cur.execute("SELECT COUNT(*) FROM workspaces")
        if cur.fetchone()[0] == 0:
            now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            for slug, ws in default_workspaces.items():
                cur.execute(
                    """
                    INSERT INTO workspaces (
                        slug, id, name, niche, trend_queries_json,
                        target_monthly_posts, accounts_json, visual_json,
                        schedule_slots_json, contact_json, locked_permanent, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        slug,
                        ws.get('id', ''),
                        ws.get('name', slug),
                        ws.get('niche', ''),
                        json.dumps(ws.get('trend_queries', []), ensure_ascii=False),
                        ws.get('target_monthly_posts', 16),
                        json.dumps(ws.get('accounts', {}), ensure_ascii=False),
                        json.dumps(ws.get('visual', {}), ensure_ascii=False),
                        json.dumps(ws.get('schedule_slots', []), ensure_ascii=False),
                        json.dumps(ws.get('contact', {}), ensure_ascii=False),
                        1 if ws.get('locked_permanent') else 0,
                        now_str,
                    ),
                )

        # Migrate legacy generated_items.json if drafts table is empty
        if legacy_drafts_file and os.path.exists(legacy_drafts_file):
            cur.execute("SELECT COUNT(*) FROM drafts")
            if cur.fetchone()[0] == 0:
                try:
                    with open(legacy_drafts_file, "r", encoding="utf-8") as f:
                        legacy_items = json.load(f)
                    for item in legacy_items:
                        _insert_draft_row(cur, item)
                except Exception as e:
                    print(f"[DB] Warning migrating legacy drafts: {e}")


def _row_to_workspace(row) -> dict:
    return {
        'slug': row['slug'],
        'id': row['id'],
        'name': row['name'],
        'niche': row['niche'],
        'trend_queries': json.loads(row['trend_queries_json'] or '[]'),
        'target_monthly_posts': row['target_monthly_posts'],
        'accounts': json.loads(row['accounts_json'] or '{}'),
        'visual': json.loads(row['visual_json'] or '{}'),
        'schedule_slots': json.loads(row['schedule_slots_json'] or '[]'),
        'contact': json.loads(row['contact_json'] or '{}'),
        'locked_permanent': bool(row['locked_permanent']),
        'created_at': row['created_at'],
    }


def get_all_workspaces() -> dict:
    with get_conn() as conn:
        rows = conn.execute("SELECT * FROM workspaces ORDER BY locked_permanent DESC, created_at ASC").fetchall()
        return {r['slug']: _row_to_workspace(r) for r in rows}


def get_workspace(slug: str) -> dict | None:
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM workspaces WHERE slug = ?", (slug,)).fetchone()
        return _row_to_workspace(row) if row else None


def upsert_workspace(slug: str, data: dict):
    now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with get_conn() as conn:
        existing = conn.execute("SELECT created_at, locked_permanent FROM workspaces WHERE slug = ?", (slug,)).fetchone()
        created_at = existing['created_at'] if existing else now_str
        locked = existing['locked_permanent'] if existing else (1 if data.get('locked_permanent') else 0)
        conn.execute(
            """
            INSERT INTO workspaces (
                slug, id, name, niche, trend_queries_json,
                target_monthly_posts, accounts_json, visual_json,
                schedule_slots_json, contact_json, locked_permanent, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(slug) DO UPDATE SET
                id = excluded.id,
                name = excluded.name,
                niche = excluded.niche,
                trend_queries_json = excluded.trend_queries_json,
                target_monthly_posts = excluded.target_monthly_posts,
                accounts_json = excluded.accounts_json,
                visual_json = excluded.visual_json,
                schedule_slots_json = excluded.schedule_slots_json,
                contact_json = excluded.contact_json
            """,
            (
                slug,
                data.get('id', ''),
                data.get('name', slug),
                data.get('niche', ''),
                json.dumps(data.get('trend_queries', []), ensure_ascii=False),
                int(data.get('target_monthly_posts', 16)),
                json.dumps(data.get('accounts', {}), ensure_ascii=False),
                json.dumps(data.get('visual', {}), ensure_ascii=False),
                json.dumps(data.get('schedule_slots', []), ensure_ascii=False),
                json.dumps(data.get('contact', {}), ensure_ascii=False),
                locked,
                created_at,
            ),
        )


def delete_workspace(slug: str) -> bool:
    with get_conn() as conn:
        row = conn.execute("SELECT locked_permanent FROM workspaces WHERE slug = ?", (slug,)).fetchone()
        if not row or row['locked_permanent']:
            return False
        conn.execute("DELETE FROM workspaces WHERE slug = ?", (slug,))
        conn.execute("DELETE FROM workspace_trends WHERE workspace = ?", (slug,))
        return True


def _insert_draft_row(cur, item: dict):
    cd = item.get('content_data') or {}
    cur.execute(
        """
        INSERT INTO drafts (
            id, workspace, created_at, keyword, headline, topic,
            content_data_json, caption, image_prompt, image_path, image_url,
            recommended_schedule_json, status, scheduled_at, aidelly_res_json, generation_source
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(id) DO UPDATE SET
            content_data_json = excluded.content_data_json,
            caption = excluded.caption,
            image_prompt = excluded.image_prompt,
            image_path = excluded.image_path,
            image_url = excluded.image_url,
            recommended_schedule_json = excluded.recommended_schedule_json,
            status = excluded.status,
            scheduled_at = excluded.scheduled_at,
            aidelly_res_json = excluded.aidelly_res_json,
            generation_source = excluded.generation_source
        """,
        (
            item['id'],
            item['workspace'],
            item.get('created_at', datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
            item.get('keyword', ''),
            cd.get('headline', ''),
            cd.get('topic', ''),
            json.dumps(cd, ensure_ascii=False),
            item.get('caption', ''),
            item.get('image_prompt', ''),
            item.get('image_path'),
            item.get('image_url'),
            json.dumps(item.get('recommended_schedule'), ensure_ascii=False) if item.get('recommended_schedule') else None,
            item.get('status', 'DRAFT_READY'),
            item.get('scheduled_at'),
            json.dumps(item.get('aidelly_res'), ensure_ascii=False) if item.get('aidelly_res') else None,
            item.get('generation_source', 'gemini'),
        ),
    )


def _row_to_draft(row) -> dict:
    return {
        'id': row['id'],
        'workspace': row['workspace'],
        'created_at': row['created_at'],
        'keyword': row['keyword'],
        'content_data': json.loads(row['content_data_json'] or '{}'),
        'caption': row['caption'],
        'image_prompt': row['image_prompt'],
        'image_path': row['image_path'],
        'image_url': row['image_url'],
        'recommended_schedule': json.loads(row['recommended_schedule_json']) if row['recommended_schedule_json'] else None,
        'status': row['status'],
        'scheduled_at': row['scheduled_at'],
        'aidelly_res': json.loads(row['aidelly_res_json']) if row['aidelly_res_json'] else None,
        'generation_source': row['generation_source'],
    }


def save_draft(item: dict):
    with get_conn() as conn:
        _insert_draft_row(conn.cursor(), item)


def get_draft(item_id: str) -> dict | None:
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM drafts WHERE id = ?", (item_id,)).fetchone()
        return _row_to_draft(row) if row else None


def list_drafts(workspace: str = None, limit: int = 20) -> list:
    with get_conn() as conn:
        if workspace:
            rows = conn.execute(
                "SELECT * FROM drafts WHERE workspace = ? ORDER BY created_at DESC LIMIT ?",
                (workspace, limit),
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT * FROM drafts ORDER BY created_at DESC LIMIT ?",
                (limit,),
            ).fetchall()
        return [_row_to_draft(r) for r in rows]


def get_recent_topics(workspace: str, limit: int = 15) -> list[dict]:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT headline, topic, keyword FROM drafts WHERE workspace = ? ORDER BY created_at DESC LIMIT ?",
            (workspace, limit),
        ).fetchall()
        return [{'headline': r['headline'], 'topic': r['topic'], 'keyword': r['keyword']} for r in rows]


def enqueue_quota_job(job: dict):
    now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO quota_queue (
                id, workspace, payload_json, status, preferred_model,
                error_message, resume_at_wib, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                job['id'],
                job['workspace'],
                json.dumps(job['payload'], ensure_ascii=False),
                job.get('status', 'PAUSED_QUOTA'),
                job.get('preferred_model', ''),
                job.get('error_message', ''),
                job['resume_at_wib'],
                now_str,
                now_str,
            ),
        )


def list_quota_queue(workspace: str = None, status: str = None) -> list:
    query = "SELECT * FROM quota_queue WHERE 1=1"
    params = []
    if workspace:
        query += " AND workspace = ?"
        params.append(workspace)
    if status:
        query += " AND status = ?"
        params.append(status)
    query += " ORDER BY created_at DESC"

    with get_conn() as conn:
        rows = conn.execute(query, params).fetchall()
        return [
            {
                'id': r['id'],
                'workspace': r['workspace'],
                'payload': json.loads(r['payload_json'] or '{}'),
                'status': r['status'],
                'preferred_model': r['preferred_model'],
                'error_message': r['error_message'],
                'resume_at_wib': r['resume_at_wib'],
                'created_at': r['created_at'],
                'updated_at': r['updated_at'],
            }
            for r in rows
        ]


def update_quota_job(job_id: str, status: str, error_message: str = None):
    now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with get_conn() as conn:
        if error_message is not None:
            conn.execute(
                "UPDATE quota_queue SET status = ?, error_message = ?, updated_at = ? WHERE id = ?",
                (status, error_message, now_str, job_id),
            )
        else:
            conn.execute(
                "UPDATE quota_queue SET status = ?, updated_at = ? WHERE id = ?",
                (status, now_str, job_id),
            )


def delete_quota_job(job_id: str):
    with get_conn() as conn:
        conn.execute("DELETE FROM quota_queue WHERE id = ?", (job_id,))


def get_workspace_trends_cache(workspace: str) -> dict | None:
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM workspace_trends WHERE workspace = ?", (workspace,)).fetchone()
        if not row:
            return None
        return {
            'workspace': row['workspace'],
            'updated_at': row['updated_at'],
            'display_date': row['display_date'],
            'recommended_angles': json.loads(row['angles_json'] or '[]'),
            'raw_news': json.loads(row['raw_news_json'] or '[]'),
            'source': row['source'],
        }


def save_workspace_trends_cache(workspace: str, data: dict):
    with get_conn() as conn:
        conn.execute(
            """
            INSERT INTO workspace_trends (workspace, updated_at, display_date, angles_json, raw_news_json, source)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(workspace) DO UPDATE SET
                updated_at = excluded.updated_at,
                display_date = excluded.display_date,
                angles_json = excluded.angles_json,
                raw_news_json = excluded.raw_news_json,
                source = excluded.source
            """,
            (
                workspace,
                data['updated_at'],
                data['display_date'],
                json.dumps(data.get('recommended_angles', []), ensure_ascii=False),
                json.dumps(data.get('raw_news', []), ensure_ascii=False),
                data.get('source', 'gemini'),
            ),
        )
