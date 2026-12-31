from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from redis.asyncio import Redis

from app.dependencies import get_redis
from app.schemas import (
    DocumentAnalysisRequest,
    DocumentAnalysisResponse,
)
from app.services.analysis_cache import get_or_compute_analysis

analyzeRouter = APIRouter()


@analyzeRouter.post("/analyze", response_model=DocumentAnalysisResponse)
async def analyze_endpoint(
    request: DocumentAnalysisRequest,
    redis: Annotated[Redis, Depends(get_redis)],
):
    result, status = await get_or_compute_analysis(
        redis_client=redis, text=request.text, max_results=request.max_results
    )
    return JSONResponse(content=result, headers={"X-Cache": status.value})
