"""Tests for lossless text compression benchmarks."""

from app.services.samples import TEXT_SAMPLES
from app.services.text_benchmark import benchmark_text


def test_all_codecs_round_trip_and_compress() -> None:
    text = TEXT_SAMPLES["json-events"]["text"]
    payload = benchmark_text(text, repeats=2)
    assert payload["original_bytes"] > 0
    assert payload["winner"] in {"zlib", "gzip", "bz2", "lzma"}
    codecs = {item["codec"] for item in payload["results"]}
    assert codecs == {"zlib", "gzip", "bz2", "lzma"}
    for item in payload["results"]:
        assert item["round_trip_ok"] is True
        assert item["compressed_bytes"] > 0
        assert item["compression_ratio"] > 1.0
        assert item["bits_per_character"] > 0
        assert item["encode_mib_s"] >= 0
        assert item["decode_mib_s"] >= 0


def test_unknown_codec_raises() -> None:
    try:
        benchmark_text("hello", codecs=["snappy"])
        raise AssertionError("Expected ValueError")
    except ValueError as exc:
        assert "Unknown codecs" in str(exc)
