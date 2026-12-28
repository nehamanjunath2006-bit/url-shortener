from collections import OrderedDict
from threading import Lock
from time import monotonic

cache = OrderedDict()
lock = Lock()
MAX_ENTRIES = 4096

def get_url(short_code):
    with lock:
        item = cache.get(short_code)
        if item is None:
            return None
        url, expires = item
        if expires <= monotonic():
            cache.pop(short_code, None)
            return None
        cache.move_to_end(short_code)
        return url

def set_url(short_code, long_url, ttl=86400):
    with lock:
        cache[short_code] = (long_url, monotonic() + ttl)
        cache.move_to_end(short_code)
        while len(cache) > MAX_ENTRIES:
            cache.popitem(last=False)
