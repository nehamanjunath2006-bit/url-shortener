import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DB_PATH = Path(os.environ.get("URL_SHORTENER_DB", str(ROOT / "url_shortener.db")))
# Optional public origin, e.g. https://short.example.com (no trailing slash)
PUBLIC_BASE_URL = os.environ.get("PUBLIC_BASE_URL", "").rstrip("/")
