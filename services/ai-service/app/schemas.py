from typing import Annotated

from pydantic import BaseModel, Field, field_validator


class DocumentAnalysisRequest(BaseModel):
    text: Annotated[str, Field(min_length=1, max_length=20000)]
    max_results: Annotated[int, Field(ge=1, le=12)] = 5

    @field_validator("text")
    @classmethod
    def rejectWhiteSpace(cls, v: str):
        if not v.strip():
            raise ValueError("Text must contain some real words, not space only.")
        return v.lower()


class DocumentAnalysisResponse(BaseModel):
    character_count: Annotated[int, Field(ge=0)]
    word_count: Annotated[int, Field(ge=0)]
    sentence_count: Annotated[int, Field(ge=0)]
    average_word_length: Annotated[float | int, Field(ge=0)]
    keywords: list[tuple[str, int]]


class AnalyzerDependencyReturns(DocumentAnalysisResponse):
    pass
