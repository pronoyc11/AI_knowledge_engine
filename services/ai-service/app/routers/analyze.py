from collections.abc import Callable
from typing import Annotated

from fastapi import APIRouter, Depends

from app.dependencies import get_analyzer
from app.schemas import (
    DocumentAnalysisRequest,
    DocumentAnalysisResponse,
)

analyzeRouter = APIRouter()


@analyzeRouter.post("/analyze", response_model=DocumentAnalysisResponse)
async def analyze_endpoint(
    request: DocumentAnalysisRequest,
    analyzer: Annotated[Callable, Depends(get_analyzer)],
):
    response = analyzer(request.text, request.max_results)
    return response
