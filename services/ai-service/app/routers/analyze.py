
from collections.abc import Callable
from typing import Annotated

from fastapi import APIRouter, Depends, Response
from redis.asyncio import Redis

from app.dependencies import get_analyzer, get_redis
from app.schemas import (
    DocumentAnalysisRequest,
    DocumentAnalysisResponse,
)
from app.services.analysis_cache import get_or_compute_analysis

analyzeRouter = APIRouter()


@analyzeRouter.post(
    "/analyze",
    response_model=DocumentAnalysisResponse,
)
async def analyze_endpoint(
    request: DocumentAnalysisRequest,
    response: Response,
    redis: Annotated[
        Redis | None,
        Depends(get_redis),
    ],
    analyzer: Annotated[
        Callable,
        Depends(get_analyzer),
    ],
):
    result, status = await get_or_compute_analysis(
        redis_client=redis,
        text=request.text,
        max_results=request.max_results,
        analyzer=analyzer,
    )

    response.headers["X-Cache"] = status.value

    return result
