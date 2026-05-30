from fastapi import Request, HTTPException
from collections import defaultdict
import time

request_counts: dict = defaultdict(list)

RATE_LIMIT = 10       # max requests
WINDOW_SECONDS = 60   # per minute

def rate_limit(request: Request):
    ip = request.client.host
    now = time.time()

    # Remove requests outside the current window
    request_counts[ip] = [
        t for t in request_counts[ip]
        if now - t < WINDOW_SECONDS
    ]

    if len(request_counts[ip]) >= RATE_LIMIT:
        raise HTTPException(
            status_code=429,
            detail="Too many requests. Please wait a minute."
        )

    request_counts[ip].append(now)
