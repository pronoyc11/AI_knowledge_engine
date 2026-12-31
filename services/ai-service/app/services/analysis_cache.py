
import hashlib
import json
import logging
from collections.abc import Callable
from enum import Enum

from redis.asyncio import Redis
from redis.exceptions import RedisError
from starlette.concurrency import run_in_threadpool

from app.schemas import DocumentAnalysisResponse
from app.services.analyzer import analyze_result

logger = logging.getLogger(__name__)

CACHE_SCHEMA_VERSION = "v1"
CACHE_NAMESPACE = "local-dev"
CACHE_TTL = 300


class CacheStatus(str, Enum):
    HIT = "HIT"
    MISS = "MISS"
    BYPASS = "BYPASS"
class FakeRedis:
    
    def __init__(self):
        self.data = {}
        self.ttls = {}
        self.fail_get = False
        self.fail_set = False
        self.get_calls = 0
        self.set_calls = 0

    async def get(self, key):
        self.get_calls += 1

        if self.fail_get:
            raise RedisError("Redis GET failed")

        return self.data.get(key)

    async def set(self, key, value, ex=None):
        self.set_calls += 1

        if self.fail_set:
            raise RedisError("Redis SET failed")

        self.data[key] = value
        self.ttls[key] = ex
        return True

    async def delete(self, key):
        self.data.pop(key, None)
        self.ttls.pop(key, None)
        return 1




def build_cache_key(text: str, max_results: int) -> str:
    payload = json.dumps(
        {
            "text": text,
            "max_results": max_results,
        },
        sort_keys=True,
        separators=(",", ":"),
    )

    digest = hashlib.sha256(
        payload.encode("utf-8")
    ).hexdigest()

    return (
        f"analysis:{CACHE_SCHEMA_VERSION}:"
        f"{CACHE_NAMESPACE}:{digest}"
    )


async def _run_analyzer(
    analyzer: Callable,
    text: str,
    max_results: int,
) -> analyze_result:
    # The analyzer is synchronous. Run it in a worker thread
    # so it does not block FastAPI's async event loop.
    return await run_in_threadpool(
        analyzer,
        text,
        max_results,
    )


async def get_or_compute_analysis(
    redis_client: Redis | None | FakeRedis,
    text: str,
    max_results: int,
    analyzer: Callable,
) :

    cache_key = build_cache_key(text, max_results)

    # No Redis client: compute without caching.
    if redis_client is None:
        result = await _run_analyzer(
            analyzer,
            text,
            max_results,
        )
        return result, CacheStatus.BYPASS

    # 1. Try reading from Redis.
    try:
        cached_value = await redis_client.get(cache_key)

    except RedisError:
        logger.warning(
            "Redis GET failed; bypassing cache.",
            exc_info=True,
        )

        result = await _run_analyzer(
            analyzer,
            text,
            max_results,
        )

        return result, CacheStatus.BYPASS

    if cached_value is not None:
        try:
            cached_result = json.loads(cached_value)

            validated_result = (
                DocumentAnalysisResponse
                .model_validate(cached_result)
            )

            return (
                validated_result.model_dump(mode="json"),
                CacheStatus.HIT,
            )

        except (json.JSONDecodeError, TypeError, ValueError):
            logger.warning(
                "Invalid cached result; recomputing."
            )

        try:
            await redis_client.delete(cache_key)
        except RedisError:
            logger.warning(
                "Could not delete invalid cache entry.",
                exc_info=True,
            )
        try:
            cached_result = json.loads(cached_value)

            if isinstance(cached_result, dict):
                return cached_result, CacheStatus.HIT

        except (json.JSONDecodeError, TypeError):
            logger.warning(
                "Invalid cached JSON; recomputing result."
            )


        try:
            await redis_client.delete(cache_key)
        except RedisError:
            logger.warning(
                "Could not delete corrupt cache entry.",
                exc_info=True,
            )

    # 3. Cache miss: calculate the result.
    result = await _run_analyzer(
        analyzer,
        text,
        max_results,
    )

    # 4. Try writing the result to Redis.
    try:
        serialized_result = json.dumps(
            result,
            sort_keys=True,
        )

        await redis_client.set(
            cache_key,
            serialized_result,
            ex=CACHE_TTL,
        )

    except RedisError:
        logger.warning(
            "Redis SET failed; returning computed result.",
            exc_info=True,
        )

        return result, CacheStatus.BYPASS

    return result, CacheStatus.MISS
