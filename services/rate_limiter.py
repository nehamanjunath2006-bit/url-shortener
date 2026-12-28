from collections import deque
from threading import Lock
from time import monotonic

requests = {}
lock = Lock()

def is_allowed(ip):
    now = monotonic()
    with lock:
        if len(requests) >= 10000:
            for key, times in list(requests.items()):
                if not times or now - times[-1] >= 60:
                    requests.pop(key, None)
            if len(requests) >= 10000 and ip not in requests:
                return False
        times = requests.setdefault(ip, deque())
        while times and now - times[0] >= 60:
            times.popleft()
        if len(times) >= 100:
            return False
        times.append(now)
        return True
