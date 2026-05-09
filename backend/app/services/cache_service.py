import json
import logging
import time
from hashlib import sha256
from typing import Any

from app.config import settings

logger = logging.getLogger(__name__)

try:
    import redis
    from redis import Redis
    from redis.exceptions import RedisError
except ImportError:  # pragma: no cover
    redis = None
    Redis = Any  # type: ignore[misc,assignment]

    class RedisError(Exception):
        pass


_MEMORY_CACHE: dict[str, tuple[float | None, dict[str, Any]]] = {}
_REDIS_CLIENT: Redis | None | bool = None


def _is_cache_enabled() -> bool:
    return settings.cache_enabled


def _default_ttl() -> int:
    return settings.cache_ttl


def _now() -> float:
    return time.time()


def _normalize_ttl(ttl: int | None) -> int | None:
    if ttl is None:
        ttl = _default_ttl()
    if ttl <= 0:
        return None
    return ttl


def _memory_expiry(ttl: int | None) -> float | None:
    normalized_ttl = _normalize_ttl(ttl)
    if normalized_ttl is None:
        return None
    return _now() + normalized_ttl


def _cleanup_memory_key(key: str) -> None:
    cached = _MEMORY_CACHE.get(key)
    if cached is None:
        return

    expires_at, _ = cached
    if expires_at is not None and expires_at <= _now():
        _MEMORY_CACHE.pop(key, None)


def _get_redis_client() -> Redis | None:
    global _REDIS_CLIENT

    if not _is_cache_enabled() or not settings.redis_url:
        return None

    if _REDIS_CLIENT is False:
        return None

    if _REDIS_CLIENT is not None:
        return _REDIS_CLIENT

    if redis is None:
        logger.warning("Redis URL is configured but redis package is not installed. Falling back to memory cache.")
        _REDIS_CLIENT = False
        return None

    try:
        client = redis.Redis.from_url(settings.redis_url, decode_responses=True)
        client.ping()
        _REDIS_CLIENT = client
        return client
    except Exception as exc:  # pragma: no cover
        logger.warning("Failed to connect to Redis, falling back to memory cache: %s", exc)
        _REDIS_CLIENT = False
        return None


def get_cache(key: str):
    if not _is_cache_enabled():
        return None

    redis_client = _get_redis_client()
    if redis_client is not None:
        try:
            cached_value = redis_client.get(key)
            if cached_value is None:
                return None
            value = json.loads(cached_value)
            return value if isinstance(value, dict) else None
        except (RedisError, json.JSONDecodeError, TypeError) as exc:
            logger.warning("Failed to read cache key %s from Redis: %s", key, exc)

    _cleanup_memory_key(key)
    cached = _MEMORY_CACHE.get(key)
    if cached is None:
        return None

    _, value = cached
    return value


def set_cache(key: str, value: dict, ttl: int | None = None) -> None:
    if not _is_cache_enabled():
        return

    redis_client = _get_redis_client()
    normalized_ttl = _normalize_ttl(ttl)
    if redis_client is not None:
        try:
            serialized_value = json.dumps(value, ensure_ascii=False)
            if normalized_ttl is None:
                redis_client.set(key, serialized_value)
            else:
                redis_client.set(key, serialized_value, ex=normalized_ttl)
            return
        except (RedisError, TypeError, ValueError) as exc:
            logger.warning("Failed to write cache key %s to Redis: %s", key, exc)

    _MEMORY_CACHE[key] = (_memory_expiry(ttl), value)


def delete_cache(key: str) -> None:
    redis_client = _get_redis_client()
    if redis_client is not None:
        try:
            redis_client.delete(key)
        except RedisError as exc:
            logger.warning("Failed to delete cache key %s from Redis: %s", key, exc)

    _MEMORY_CACHE.pop(key, None)


def clear_memory_cache() -> None:
    _MEMORY_CACHE.clear()


def build_resume_parse_cache_key(file_sha256: str) -> str:
    return f"resume_parse:{file_sha256}"


def build_resume_match_cache_key(resume_id: str, job_description: str) -> str:
    job_description_sha256 = sha256(job_description.encode("utf-8")).hexdigest()
    return f"resume_match:{resume_id}:{job_description_sha256}"
