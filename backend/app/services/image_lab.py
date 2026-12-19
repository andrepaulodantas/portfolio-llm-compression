"""Procedural image generation and real codec / SVD compression metrics."""

from __future__ import annotations

import base64
import io
import math
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from app.core.config import settings

DEFAULT_SIZE = 384


def _to_png_bytes(image: Image.Image) -> bytes:
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()


def encode_preview(image: Image.Image, fmt: str = "PNG", quality: int = 90) -> tuple[bytes, str]:
    """Encode an image and return bytes plus MIME type."""
    buffer = io.BytesIO()
    save_kwargs: dict = {}
    mime = "image/png"
    if fmt.upper() == "JPEG":
        image = image.convert("RGB")
        save_kwargs = {"quality": quality, "optimize": True}
        mime = "image/jpeg"
    elif fmt.upper() == "WEBP":
        save_kwargs = {"quality": quality, "method": 4}
        mime = "image/webp"
    elif fmt.upper() == "PNG":
        save_kwargs = {"optimize": True, "compress_level": 9}
        mime = "image/png"
    image.save(buffer, format=fmt.upper(), **save_kwargs)
    return buffer.getvalue(), mime


def image_to_data_url(payload: bytes, mime: str) -> str:
    """Return a browser-ready data URL."""
    encoded = base64.b64encode(payload).decode("ascii")
    return f"data:{mime};base64,{encoded}"


def numpy_to_image(array: np.ndarray) -> Image.Image:
    """Convert a uint8 HxWx3 array to a Pillow image."""
    clipped = np.clip(array, 0, 255).astype(np.uint8)
    return Image.fromarray(clipped, mode="RGB")


def image_to_numpy(image: Image.Image) -> np.ndarray:
    """Convert a Pillow image to a float64 RGB array."""
    return np.asarray(image.convert("RGB"), dtype=np.float64)


def generate_spectrum(size: int = DEFAULT_SIZE) -> Image.Image:
    """Create a high-frequency test chart with bars, chirps, and gratings."""
    y, x = np.mgrid[0:size, 0:size]
    xn = x / max(1, size - 1)
    yn = y / max(1, size - 1)
    chirp = 0.5 + 0.5 * np.sin(2 * math.pi * (3 * xn + 18 * xn * xn))
    grating = 0.5 + 0.5 * np.sin(2 * math.pi * (28 * xn + 9 * yn))
    bars = ((x // max(1, size // 12)) % 2).astype(np.float64)
    radial = np.sqrt((xn - 0.5) ** 2 + (yn - 0.5) ** 2)
    rings = 0.5 + 0.5 * np.sin(42 * radial * math.pi)
    red = np.clip(255 * (0.25 + 0.75 * chirp), 0, 255)
    green = np.clip(255 * (0.15 + 0.55 * grating + 0.30 * bars), 0, 255)
    blue = np.clip(255 * (0.20 + 0.80 * rings), 0, 255)
    rgb = np.stack([red, green, blue], axis=-1)
    image = numpy_to_image(rgb)
    draw = ImageDraw.Draw(image)
    draw.rectangle((12, 12, size - 12, 46), outline=(255, 255, 255), width=2)
    draw.text((20, 20), "TOKENPRESS SPECTRUM", fill=(255, 255, 255))
    return image


def generate_terrain(size: int = DEFAULT_SIZE) -> Image.Image:
    """Create a lit procedural terrain using multi-octave value noise."""
    rng = np.random.default_rng(42)
    noise = np.zeros((size, size), dtype=np.float64)
    amplitude = 1.0
    for octave, scale in enumerate((8, 16, 32, 64, 128)):
        grid = rng.random((scale + 1, scale + 1))
        ys = np.linspace(0, scale, size)
        xs = np.linspace(0, scale, size)
        y0 = np.floor(ys).astype(int)
        x0 = np.floor(xs).astype(int)
        y1 = np.clip(y0 + 1, 0, scale)
        x1 = np.clip(x0 + 1, 0, scale)
        wy = (ys - y0)[:, None]
        wx = (xs - x0)[None, :]
        n00 = grid[y0[:, None], x0[None, :]]
        n01 = grid[y0[:, None], x1[None, :]]
        n10 = grid[y1[:, None], x0[None, :]]
        n11 = grid[y1[:, None], x1[None, :]]
        interp = (
            n00 * (1 - wy) * (1 - wx)
            + n01 * (1 - wy) * wx
            + n10 * wy * (1 - wx)
            + n11 * wy * wx
        )
        noise += amplitude * interp
        amplitude *= 0.5
        rng = np.random.default_rng(42 + octave + 1)
    noise = (noise - noise.min()) / (noise.max() - noise.min() + 1e-9)
    gy, gx = np.gradient(noise)
    light = np.clip(0.55 + 1.8 * (-gx * 0.6 - gy * 0.8), 0.15, 1.0)
    water = noise < 0.38
    red = np.where(water, 30 + 40 * noise, 70 + 140 * noise) * light
    green = np.where(water, 70 + 80 * noise, 90 + 110 * (1 - noise)) * light
    blue = np.where(water, 120 + 90 * noise, 40 + 50 * noise) * light
    sky = np.linspace(0.15, 0.0, size)[:, None]
    red = np.clip(red + 40 * sky, 0, 255)
    green = np.clip(green + 50 * sky, 0, 255)
    blue = np.clip(blue + 80 * sky, 0, 255)
    return numpy_to_image(np.stack([red, green, blue], axis=-1))


def generate_blueprint(size: int = DEFAULT_SIZE) -> Image.Image:
    """Create a diagram-like blueprint with grids, circles, and labels."""
    image = Image.new("RGB", (size, size), (12, 38, 74))
    draw = ImageDraw.Draw(image)
    step = 16
    for pos in range(0, size, step):
        color = (28, 72, 120) if pos % 64 else (70, 130, 180)
        draw.line((pos, 0, pos, size), fill=color, width=1)
        draw.line((0, pos, size, pos), fill=color, width=1)
    outer = max(8, size // 8)
    inner = max(outer + 8, size // 4)
    draw.ellipse((outer, outer, size - outer, size - outer), outline=(180, 220, 255), width=2)
    draw.ellipse((inner, inner, size - inner, size - inner), outline=(120, 190, 230), width=1)
    band = max(8, size // 12)
    inset = max(12, size // 6)
    draw.rectangle((inset, size // 2 - band, size - inset, size // 2 + band), outline=(255, 210, 90), width=2)
    margin = max(8, size // 10)
    draw.line((margin, margin, size - margin, size - margin), fill=(255, 120, 90), width=1)
    draw.line((size - margin, margin, margin, size - margin), fill=(255, 120, 90), width=1)
    try:
        font = ImageFont.load_default()
    except OSError:
        font = None
    draw.text((24, 18), "TP-LAB / BLUEPRINT", fill=(230, 240, 255), font=font)
    draw.text((24, size - 32), "RANK / QUALITY SWEEP", fill=(230, 240, 255), font=font)
    rng = np.random.default_rng(7)
    speckles = rng.integers(0, 255, size=(size, size, 3), dtype=np.uint8)
    base = np.asarray(image, dtype=np.uint8)
    mixed = np.clip(base.astype(np.int16) + ((speckles.astype(np.int16) - 128) // 18), 0, 255)
    return numpy_to_image(mixed)


GENERATORS = {
    "spectrum": generate_spectrum,
    "terrain": generate_terrain,
    "blueprint": generate_blueprint,
}


@lru_cache(maxsize=8)
def get_sample_image(sample_id: str, size: int = DEFAULT_SIZE) -> Image.Image:
    """Return a cached procedural sample image."""
    if sample_id not in GENERATORS:
        raise KeyError(sample_id)
    return GENERATORS[sample_id](size)


def load_uploaded_image(payload: bytes) -> Image.Image:
    """Decode an uploaded image and constrain its size for CPU processing."""
    if len(payload) > settings.max_image_bytes:
        raise ValueError("Uploaded image exceeds the 4 MB limit")
    image = Image.open(io.BytesIO(payload)).convert("RGB")
    width, height = image.size
    longest = max(width, height)
    if longest > settings.max_image_side:
        scale = settings.max_image_side / longest
        image = image.resize((max(1, int(width * scale)), max(1, int(height * scale))), Image.Resampling.LANCZOS)
    return image


def psnr(original: np.ndarray, compressed: np.ndarray) -> float:
    """Peak signal-to-noise ratio in decibels."""
    mse = float(np.mean((original - compressed) ** 2))
    if mse <= 1e-12:
        return 99.0
    return float(20.0 * math.log10(255.0 / math.sqrt(mse)))


def _box_filter(channel: np.ndarray, radius: int = 3) -> np.ndarray:
    """Mean filter using a vectorized integral image."""
    window = 2 * radius + 1
    padded = np.pad(channel, radius, mode="reflect")
    csum = np.cumsum(np.cumsum(padded, axis=0), axis=1)
    csum = np.pad(csum, ((1, 0), (1, 0)), mode="constant")
    total = (
        csum[window:, window:]
        - csum[:-window, window:]
        - csum[window:, :-window]
        + csum[:-window, :-window]
    )
    return total / (window * window)


def ssim(original: np.ndarray, compressed: np.ndarray) -> float:
    """Mean structural similarity over RGB channels using a box window."""
    c1 = (0.01 * 255) ** 2
    c2 = (0.03 * 255) ** 2
    scores = []
    for channel in range(3):
        x = original[:, :, channel]
        y = compressed[:, :, channel]
        mu_x = _box_filter(x)
        mu_y = _box_filter(y)
        sigma_x = _box_filter(x * x) - mu_x * mu_x
        sigma_y = _box_filter(y * y) - mu_y * mu_y
        sigma_xy = _box_filter(x * y) - mu_x * mu_y
        numerator = (2 * mu_x * mu_y + c1) * (2 * sigma_xy + c2)
        denominator = (mu_x * mu_x + mu_y * mu_y + c1) * (sigma_x + sigma_y + c2)
        scores.append(float(np.mean(numerator / (denominator + 1e-12))))
    return float(np.clip(np.mean(scores), 0.0, 1.0))


def svd_compress(image: Image.Image, rank: int) -> tuple[Image.Image, int]:
    """Reconstruct an image from a truncated SVD and estimate factor storage."""
    array = image_to_numpy(image)
    height, width, channels = array.shape
    rank = int(np.clip(rank, 1, min(height, width)))
    reconstructed = np.zeros_like(array)
    stored = 0
    for channel in range(channels):
        matrix = array[:, :, channel]
        u, singular, vt = np.linalg.svd(matrix, full_matrices=False)
        reconstructed[:, :, channel] = (u[:, :rank] * singular[:rank]) @ vt[:rank, :]
        stored += rank * (height + width + 1) * 4
    return numpy_to_image(reconstructed), stored


def _metrics_for_pair(
    original: Image.Image,
    restored: Image.Image,
    original_bytes: int,
    compressed_bytes: int,
) -> dict:
    original_arr = image_to_numpy(original)
    restored_arr = image_to_numpy(restored.resize(original.size, Image.Resampling.BICUBIC))
    reduction = 0.0 if original_bytes == 0 else (1.0 - compressed_bytes / original_bytes) * 100.0
    ratio = original_bytes / compressed_bytes if compressed_bytes else 0.0
    return {
        "compressed_bytes": compressed_bytes,
        "original_bytes": original_bytes,
        "reduction_pct": round(reduction, 2),
        "compression_ratio": round(ratio, 4),
        "psnr_db": round(psnr(original_arr, restored_arr), 3),
        "ssim": round(ssim(original_arr, restored_arr), 4),
        "bits_per_pixel": round((compressed_bytes * 8) / (original.size[0] * original.size[1]), 4),
    }


def compress_image(
    image: Image.Image,
    quality: int = 60,
    rank: int = 24,
    include_curves: bool = True,
) -> dict:
    """Compare JPEG, WebP, PNG, and SVD reconstructions for one image."""
    quality = int(np.clip(quality, 5, 95))
    rank = int(np.clip(rank, 2, min(image.size)))
    original_png, _ = encode_preview(image, "PNG")
    original_bytes = len(original_png)
    original_preview = image_to_data_url(original_png, "image/png")

    results = []

    jpeg_bytes, jpeg_mime = encode_preview(image, "JPEG", quality=quality)
    jpeg_image = Image.open(io.BytesIO(jpeg_bytes)).convert("RGB")
    jpeg_metrics = _metrics_for_pair(image, jpeg_image, original_bytes, len(jpeg_bytes))
    results.append(
        {
            "codec": "jpeg",
            "label": "JPEG",
            "quality": quality,
            "preview": image_to_data_url(jpeg_bytes, jpeg_mime),
            **jpeg_metrics,
        }
    )

    webp_bytes, webp_mime = encode_preview(image, "WEBP", quality=quality)
    webp_image = Image.open(io.BytesIO(webp_bytes)).convert("RGB")
    webp_metrics = _metrics_for_pair(image, webp_image, original_bytes, len(webp_bytes))
    results.append(
        {
            "codec": "webp",
            "label": "WebP",
            "quality": quality,
            "preview": image_to_data_url(webp_bytes, webp_mime),
            **webp_metrics,
        }
    )

    png_bytes, png_mime = encode_preview(image, "PNG")
    png_image = Image.open(io.BytesIO(png_bytes)).convert("RGB")
    png_metrics = _metrics_for_pair(image, png_image, original_bytes, len(png_bytes))
    results.append(
        {
            "codec": "png",
            "label": "PNG",
            "quality": None,
            "preview": image_to_data_url(png_bytes, png_mime),
            **png_metrics,
        }
    )

    svd_image, svd_bytes = svd_compress(image, rank)
    svd_png, svd_mime = encode_preview(svd_image, "PNG")
    svd_metrics = _metrics_for_pair(image, svd_image, original_bytes, svd_bytes)
    results.append(
        {
            "codec": "svd",
            "label": "SVD Low-Rank",
            "rank": rank,
            "preview": image_to_data_url(svd_png, svd_mime),
            "preview_png_bytes": len(svd_png),
            **svd_metrics,
        }
    )

    curves = []
    if include_curves:
        for codec, fmt in (("jpeg", "JPEG"), ("webp", "WEBP")):
            points = []
            for sweep_quality in (20, 40, 60, 80, 95):
                payload, _ = encode_preview(image, fmt, quality=sweep_quality)
                restored = Image.open(io.BytesIO(payload)).convert("RGB")
                metrics = _metrics_for_pair(image, restored, original_bytes, len(payload))
                points.append(
                    {
                        "quality": sweep_quality,
                        "bytes": metrics["compressed_bytes"],
                        "bits_per_pixel": metrics["bits_per_pixel"],
                        "psnr_db": metrics["psnr_db"],
                        "ssim": metrics["ssim"],
                    }
                )
            curves.append({"codec": codec, "points": points})
        svd_points = []
        for sweep_rank in (4, 8, 16, 32, 64):
            restored, stored = svd_compress(image, min(sweep_rank, min(image.size)))
            metrics = _metrics_for_pair(image, restored, original_bytes, stored)
            svd_points.append(
                {
                    "rank": sweep_rank,
                    "bytes": metrics["compressed_bytes"],
                    "bits_per_pixel": metrics["bits_per_pixel"],
                    "psnr_db": metrics["psnr_db"],
                    "ssim": metrics["ssim"],
                }
            )
        curves.append({"codec": "svd", "points": svd_points})

    return {
        "width": image.size[0],
        "height": image.size[1],
        "original_bytes": original_bytes,
        "original_preview": original_preview,
        "quality": quality,
        "rank": rank,
        "results": results,
        "rate_distortion": curves,
    }


def sample_preview(sample_id: str) -> dict:
    """Return a PNG preview for a procedural sample."""
    image = get_sample_image(sample_id)
    payload, mime = encode_preview(image, "PNG")
    return {
        "id": sample_id,
        "width": image.size[0],
        "height": image.size[1],
        "bytes": len(payload),
        "preview": image_to_data_url(payload, mime),
    }
