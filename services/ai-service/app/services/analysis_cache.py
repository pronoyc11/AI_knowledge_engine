import hashlib
import json
import logging
from enum import Enum

from redis.asyncio import Redis
from redis.exceptions import RedisError

from app.services.analyzer import analyze_document

CACHE_SCHEMA_VERSION = "V1"
CACHE_NAMESPACE = "local-dev"
CACHE_TTL = 300

logger = logging.getLogger(__name__)


class CACHE_STATUS(str, Enum):
    HIT = "hit"
    MISS = "miss"
    BYPASS = "bypass"


def build_cache_key(text: str, max_results: int) -> str:
    payload = json.dumps({"text": text, "max_results": max_results}, sort_keys=True)

    digest = hashlib.sha256(payload.encode("utf-8")).hexdigest()

    return f"analysis:{CACHE_SCHEMA_VERSION}:{CACHE_NAMESPACE}:{digest}"


async def get_or_compute_analysis(
    redis_client: Redis,
    text: str,
    max_results: int,
):
    the_analysis_cache_key = build_cache_key(text, max_results)

    if redis_client is not None:
        try:
            result_from_redis = await redis_client.get(the_analysis_cache_key)
        except RedisError:
            logger.warning(
                "No value for the key:%s", the_analysis_cache_key, exc_info=True
            )
            result_from_redis = None
        if result_from_redis is not None:
            
            return json.loads(result_from_redis), CACHE_STATUS.HIT
    else:
        result = analyze_document(text, max_results)
        return result, CACHE_STATUS.BYPASS

    result = analyze_document(text=text, max_results=max_results)
    print("Redis normal result", result)
    if redis_client is not None:
        try:
            await redis_client.set(
                the_analysis_cache_key, json.dumps(result, sort_keys=True), ex=CACHE_TTL
            )
        except RedisError:
            logger.warning(
                "Redis set failed for the key %s", the_analysis_cache_key, exc_info=True
            )

    return result, CACHE_STATUS.MISS
