
from collections.abc import Callable

from fastapi import Request
from redis.asyncio import Redis

from app.services.analyzer import analyze_document


def get_analyzer() -> Callable:
    return analyze_document


def get_redis(request: Request) -> Redis | None:
    return getattr(request.app.state, "redis", None)
