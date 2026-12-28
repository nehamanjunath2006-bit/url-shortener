from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, HttpUrl, Field
from config import ROOT, PUBLIC_BASE_URL
from routes.shorten import create_short_url
from routes.redirect import redirect
from routes.analytics import get_analytics
from services.db import init_db, fetch_url, get_links
from services.rate_limiter import is_allowed

@asynccontextmanager
async def lifespan(app):
    init_db()
    yield

app = FastAPI(title="Shortify URL Shortener", version="1.0.0", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")

class ShortenRequest(BaseModel):
    long_url: HttpUrl

class LinkList(BaseModel):
    codes: list[str] = Field(default_factory=list, max_length=100)

def short_url(request, code):
    # Use a configured public origin in production rather than a user-supplied Host header.
    base = PUBLIC_BASE_URL or str(request.base_url).rstrip("/")
    return f"{base}/{code}"

@app.get("/", include_in_schema=False)
def home():
    return FileResponse(ROOT / "static" / "index.html")

@app.post("/shorten", status_code=201)
def shorten_url(data: ShortenRequest, request: Request):
    ip = request.client.host if request.client else "local"
    if not is_allowed(ip):
        raise HTTPException(429, "Too many requests. Try again in a minute.")
    long_url = str(data.long_url)
    code = create_short_url(long_url)
    return {"short_url": short_url(request, code), "short_code": code, "long_url": long_url}

@app.post("/api/links")
def list_links(data: LinkList, request: Request):
    return [{**link, "short_url": short_url(request, link["short_code"])} for link in get_links(data.codes)]

@app.get("/analytics/{short_code}")
def analytics(short_code: str):
    if not fetch_url(short_code):
        raise HTTPException(404, "Short link not found.")
    return get_analytics(short_code)

@app.get("/{short_code}")
def follow(short_code: str):
    url = redirect(short_code)
    if not url:
        raise HTTPException(404, "Short link not found.")
    return RedirectResponse(url=url, status_code=302)
