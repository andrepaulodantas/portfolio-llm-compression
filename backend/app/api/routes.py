"""FastAPI routes for prompt compression, text benchmarks, and the image lab."""

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from app.api.schemas import ImageCompressRequest, PromptCompressRequest, TextBenchmarkRequest
from app.core.config import settings
from app.services.image_lab import (
    compress_image,
    get_sample_image,
    load_uploaded_image,
    sample_preview,
)
from app.services.prompt_compression import STRATEGIES, compress_prompt
from app.services.samples import list_image_samples, list_prompt_samples, list_text_samples
from app.services.text_benchmark import CODECS, benchmark_text

router = APIRouter(prefix=settings.api_prefix)


@router.get("/health")
def health() -> dict[str, str]:
    """Liveness probe."""
    return {"status": "ok", "service": settings.app_name}


@router.get("/samples/prompts")
def prompt_samples() -> dict:
    """Return built-in prompt samples."""
    return {"samples": list_prompt_samples()}


@router.get("/samples/texts")
def text_samples() -> dict:
    """Return built-in lossless text samples."""
    return {"samples": list_text_samples()}


@router.get("/samples/images")
def image_samples() -> dict:
    """Return procedural image sample metadata."""
    return {"samples": list_image_samples()}


@router.get("/samples/images/{sample_id}")
def image_sample_preview(sample_id: str) -> dict:
    """Return a PNG preview for a procedural sample image."""
    try:
        return sample_preview(sample_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Unknown image sample") from exc


@router.get("/strategies")
def strategies() -> dict:
    """List prompt compression strategies and lossless codecs."""
    return {
        "prompt_strategies": list(STRATEGIES.values()),
        "text_codecs": list(CODECS),
        "image_codecs": ["jpeg", "webp", "png", "svd"],
    }


@router.post("/compress/prompt")
def compress_prompt_route(payload: PromptCompressRequest) -> dict:
    """Compress a prompt with one or more strategies."""
    try:
        return compress_prompt(payload.text, payload.target_ratio, payload.strategies)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/benchmark/text")
def benchmark_text_route(payload: TextBenchmarkRequest) -> dict:
    """Run lossless compression benchmarks on text."""
    try:
        return benchmark_text(payload.text, payload.codecs, payload.repeats)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/compress/image")
def compress_image_route(payload: ImageCompressRequest) -> dict:
    """Compress a built-in sample image with JPEG, WebP, PNG, and SVD."""
    sample_id = payload.sample_id or "spectrum"
    try:
        image = get_sample_image(sample_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Unknown image sample") from exc
    return compress_image(image, payload.quality, payload.rank, payload.include_curves)


@router.post("/compress/image/upload")
async def compress_uploaded_image(
    file: UploadFile = File(...),
    quality: int = Form(60),
    rank: int = Form(24),
    include_curves: bool = Form(True),
) -> dict:
    """Compress a user-uploaded image."""
    payload = await file.read()
    try:
        image = load_uploaded_image(payload)
    except Exception as exc:  # noqa: BLE001 - convert decode errors into HTTP 400
        raise HTTPException(status_code=400, detail=f"Could not read image: {exc}") from exc
    quality = max(5, min(95, quality))
    rank = max(2, min(128, rank))
    return compress_image(image, quality, rank, include_curves)
