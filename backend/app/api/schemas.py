"""Pydantic request and response models for the TokenPress API."""

from pydantic import BaseModel, Field


class PromptCompressRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=80_000)
    target_ratio: float = Field(default=0.55, ge=0.15, le=0.95)
    strategies: list[str] | None = None


class TextBenchmarkRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=80_000)
    codecs: list[str] | None = None
    repeats: int = Field(default=5, ge=1, le=15)


class ImageCompressRequest(BaseModel):
    sample_id: str | None = None
    quality: int = Field(default=60, ge=5, le=95)
    rank: int = Field(default=24, ge=2, le=128)
    include_curves: bool = True
