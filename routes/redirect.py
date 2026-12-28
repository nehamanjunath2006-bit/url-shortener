from services.cache import get_url, set_url
from services.db import fetch_url, log_click

def redirect(short_code):
    url = get_url(short_code)
    if not url:
        url = fetch_url(short_code)
        if not url:
            return None
        set_url(short_code, url)
    # Count every redirect, including a cache hit.
    log_click(short_code)
    return url
