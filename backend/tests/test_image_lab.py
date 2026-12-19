"""Tests for procedural images and compression metrics."""

import numpy as np

from app.services.image_lab import (
    compress_image,
    generate_blueprint,
    generate_spectrum,
    generate_terrain,
    image_to_numpy,
    psnr,
    ssim,
    svd_compress,
)


def test_procedural_images_have_expected_shape() -> None:
    for generator in (generate_spectrum, generate_terrain, generate_blueprint):
        image = generator(128)
        assert image.size == (128, 128)
        array = image_to_numpy(image)
        assert array.shape == (128, 128, 3)
        assert array.max() > array.min()


def test_identical_images_have_perfect_scores() -> None:
    image = generate_spectrum(64)
    array = image_to_numpy(image)
    assert psnr(array, array) == 99.0
    assert ssim(array, array) > 0.99


def test_svd_rank_reduction_changes_pixels() -> None:
    image = generate_terrain(96)
    restored, stored = svd_compress(image, rank=4)
    assert stored > 0
    original = image_to_numpy(image)
    approx = image_to_numpy(restored)
    assert psnr(original, approx) < 99.0
    high_rank, _ = svd_compress(image, rank=48)
    assert psnr(original, image_to_numpy(high_rank)) > psnr(original, approx)


def test_compress_image_returns_all_codecs_and_curves() -> None:
    image = generate_blueprint(96)
    payload = compress_image(image, quality=50, rank=12, include_curves=True)
    codecs = {item["codec"] for item in payload["results"]}
    assert codecs == {"jpeg", "webp", "png", "svd"}
    for item in payload["results"]:
        assert item["compressed_bytes"] > 0
        assert item["psnr_db"] > 0
        assert 0.0 <= item["ssim"] <= 1.0
        assert item["preview"].startswith("data:image/")
    assert len(payload["rate_distortion"]) == 3
    jpeg_curve = next(curve for curve in payload["rate_distortion"] if curve["codec"] == "jpeg")
    psnr_values = [point["psnr_db"] for point in jpeg_curve["points"]]
    assert psnr_values[-1] >= psnr_values[0]
