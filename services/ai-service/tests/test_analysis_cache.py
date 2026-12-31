
import json

import pytest
from app.services.analysis_cache import (
    CACHE_TTL,
    CacheStatus,
    FakeRedis,
    build_cache_key,
    get_or_compute_analysis,
)


def make_analyzer():
    calls = []

    def analyzer(text, max_results):
        calls.append((text, max_results))

        return {
            "character_count": len(text),
            "word_count": len(text.split()),
            "sentence_count": 1,
            "average_word_length": 5.0,
            "keywords": [["python", 2]],
        }

    return analyzer, calls


@pytest.mark.asyncio
async def test_first_request_is_cache_miss():
    redis = FakeRedis()
    analyzer, calls = make_analyzer()

    result, status = await get_or_compute_analysis(
        redis, "Python Redis", 5, analyzer
    )

    assert status == CacheStatus.MISS
    assert result["word_count"] == 2
    assert len(calls) == 1
    assert redis.set_calls == 1


@pytest.mark.asyncio
async def test_identical_request_is_cache_hit():
    redis = FakeRedis()
    analyzer, calls = make_analyzer()

    first_result, first_status = await get_or_compute_analysis(
        redis, "Python Redis", 5, analyzer
    )

    second_result, second_status = await get_or_compute_analysis(
        redis, "Python Redis", 5, analyzer
    )

    assert first_status == CacheStatus.MISS
    assert second_status == CacheStatus.HIT
    assert first_result == second_result
    assert len(calls) == 1


def test_different_text_creates_different_key():
    key_one = build_cache_key("Python Redis", 5)
    key_two = build_cache_key("Python FastAPI", 5)

    assert key_one != key_two


def test_different_max_results_creates_different_key():
    key_one = build_cache_key("Python Redis", 2)
    key_two = build_cache_key("Python Redis", 5)

    assert key_one != key_two


@pytest.mark.asyncio
async def test_redis_get_failure_bypasses_cache():
    redis = FakeRedis()
    redis.fail_get = True
    analyzer, calls = make_analyzer()

    result, status = await get_or_compute_analysis(
        redis, "Python Redis", 5, analyzer
    )

    assert status == CacheStatus.BYPASS
    assert result["word_count"] == 2
    assert len(calls) == 1
    assert redis.set_calls == 0


@pytest.mark.asyncio
async def test_redis_set_failure_still_returns_result():
    redis = FakeRedis()
    redis.fail_set = True
    analyzer, calls = make_analyzer()

    result, status = await get_or_compute_analysis(
        redis, "Python Redis", 5, analyzer
    )

    assert status == CacheStatus.BYPASS
    assert result["word_count"] == 2
    assert len(calls) == 1


@pytest.mark.asyncio
async def test_cache_uses_300_second_ttl():
    redis = FakeRedis()
    analyzer, _ = make_analyzer()

    await get_or_compute_analysis(
        redis, "Python Redis", 5, analyzer
    )

    key = build_cache_key("Python Redis", 5)

    assert redis.ttls[key] == CACHE_TTL
    assert redis.ttls[key] == 300


@pytest.mark.asyncio
async def test_corrupt_cache_is_recomputed():
    redis = FakeRedis()
    analyzer, calls = make_analyzer()

    key = build_cache_key("Python Redis", 5)
    redis.data[key] = "this-is-not-json"

    result, status = await get_or_compute_analysis(
        redis, "Python Redis", 5, analyzer
    )

    assert status == CacheStatus.MISS
    assert result["word_count"] == 2
    assert len(calls) == 1

    # The corrupt value has been replaced with valid JSON.
    assert json.loads(redis.data[key]) == result
