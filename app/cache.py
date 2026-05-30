from upstash_redis import Redis
from dotenv import load_dotenv
import os

load_dotenv()

redis = Redis(
    url=os.getenv("UPSTASH_REDIS_REST_URL"),
    token=os.getenv("UPSTASH_REDIS_REST_TOKEN")
)

CACHE_EXPIRY = 3600  # cache URLs for 1 hour

async def get_cached_url(short_code: str) -> str | None:
    try:
        return redis.get(short_code)
    except Exception:
        return None

async def set_cached_url(short_code: str, original_url: str):
    try:
        redis.set(short_code, original_url, ex=CACHE_EXPIRY)
    except Exception:
        pass

async def delete_cached_url(short_code: str):
    try:
        redis.delete(short_code)
    except Exception:
        pass
