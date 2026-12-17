import json
import redis
from app.core.config import REDIS_URL, CACHE_TTL_SECONDS

_client = None

def get_redis():
    global _client
    if _client is None:
        _client = redis.Redis.from_url(REDIS_URL, decode_responses=True)
    return _client

def cache_get(parcel_id: int):
    try:
        value = get_redis().get(f"parcel:{parcel_id}")
        return json.loads(value) if value else None
    except redis.RedisError:
        # Cache outages should not make parcel reads unavailable.
        return None

def cache_set(parcel_id: int, payload: dict):
    try:
        get_redis().setex(f"parcel:{parcel_id}", CACHE_TTL_SECONDS, json.dumps(payload, default=str))
    except redis.RedisError:
        pass

def cache_delete(parcel_id: int):
    try:
        get_redis().delete(f"parcel:{parcel_id}")
    except redis.RedisError:
        pass
