import sqlite3
from contextlib import contextmanager
from config import DB_PATH
from services.encoder import encode_base62

@contextmanager
def connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.row_factory = sqlite3.Row
    try:
        with conn:
            yield conn
    finally:
        conn.close()

def init_db():
    with connection() as conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS urls (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            long_url TEXT NOT NULL,
            short_code TEXT UNIQUE,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS analytics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            short_code TEXT NOT NULL,
            clicked_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        CREATE INDEX IF NOT EXISTS analytics_code ON analytics(short_code);
        """)
        # Keep tables from an earlier local demo if compatible.
        cols = {row["name"] for row in conn.execute("PRAGMA table_info(urls)")}
        if "created_at" not in cols:
            conn.execute("ALTER TABLE urls ADD COLUMN created_at TEXT")
            conn.execute("UPDATE urls SET created_at = CURRENT_TIMESTAMP WHERE created_at IS NULL")

def insert_url(long_url):
    with connection() as conn:
        cur = conn.execute("INSERT INTO urls (long_url, created_at) VALUES (?, CURRENT_TIMESTAMP)", (long_url,))
        url_id = cur.lastrowid
        code = encode_base62(url_id)
        conn.execute("UPDATE urls SET short_code = ? WHERE id = ?", (code, url_id))
        return url_id

def fetch_url(short_code):
    with connection() as conn:
        row = conn.execute("SELECT long_url FROM urls WHERE short_code = ?", (short_code,)).fetchone()
        return row["long_url"] if row else None

def log_click(short_code):
    with connection() as conn:
        conn.execute("INSERT INTO analytics (short_code) VALUES (?)", (short_code,))

def get_analytics(short_code):
    with connection() as conn:
        rows = conn.execute("SELECT DATE(clicked_at) AS day, COUNT(*) AS clicks FROM analytics WHERE short_code = ? GROUP BY day ORDER BY day", (short_code,)).fetchall()
        return {"short_code": short_code, "total_clicks": sum(r["clicks"] for r in rows), "time_stats": [dict(r) for r in rows]}

def get_links(codes):
    if not codes:
        return []
    codes = list(dict.fromkeys(codes))[:100]
    placeholders = ",".join("?" for _ in codes)
    with connection() as conn:
        rows = conn.execute(f"""
        SELECT u.long_url, u.short_code, u.created_at,
               (SELECT COUNT(*) FROM analytics a WHERE a.short_code=u.short_code) AS clicks
        FROM urls u WHERE u.short_code IN ({placeholders}) ORDER BY u.id DESC
        """, codes).fetchall()
        return [dict(row) for row in rows]
