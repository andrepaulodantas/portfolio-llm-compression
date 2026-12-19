"""Lossless text compression benchmarks using the Python standard library."""

from __future__ import annotations

import bz2
import gzip
import lzma
import time
import zlib
from collections.abc import Callable

CodecFn = Callable[[bytes], bytes]


CODECS: dict[str, tuple[CodecFn, CodecFn]] = {
    "zlib": (lambda data: zlib.compress(data, level=9), zlib.decompress),
    "gzip": (lambda data: gzip.compress(data, compresslevel=9), gzip.decompress),
    "bz2": (lambda data: bz2.compress(data, compresslevel=9), bz2.decompress),
    "lzma": (lambda data: lzma.compress(data, preset=6), lzma.decompress),
}


def _throughput_mib(byte_count: int, seconds: float) -> float:
    if seconds <= 0:
        return 0.0
    return (byte_count / (1024 * 1024)) / seconds


def benchmark_text(text: str, codecs: list[str] | None = None, repeats: int = 5) -> dict:
    """Benchmark selected lossless codecs on UTF-8 text."""
    selected = codecs or list(CODECS)
    unknown = [name for name in selected if name not in CODECS]
    if unknown:
        raise ValueError(f"Unknown codecs: {', '.join(unknown)}")

    payload = text.encode("utf-8")
    original_bytes = len(payload)
    original_chars = max(1, len(text))
    results = []

    for name in selected:
        encoder, decoder = CODECS[name]
        encode_times: list[float] = []
        decode_times: list[float] = []
        compressed = b""
        restored = b""
        for _ in range(max(1, repeats)):
            started = time.perf_counter()
            compressed = encoder(payload)
            encode_times.append(time.perf_counter() - started)
            started = time.perf_counter()
            restored = decoder(compressed)
            decode_times.append(time.perf_counter() - started)
        if restored != payload:
            raise RuntimeError(f"{name} failed round-trip verification")
        compressed_bytes = len(compressed)
        encode_s = sorted(encode_times)[len(encode_times) // 2]
        decode_s = sorted(decode_times)[len(decode_times) // 2]
        ratio = original_bytes / compressed_bytes if compressed_bytes else 0.0
        results.append(
            {
                "codec": name,
                "original_bytes": original_bytes,
                "compressed_bytes": compressed_bytes,
                "compression_ratio": round(ratio, 4),
                "space_saving_pct": round((1.0 - compressed_bytes / original_bytes) * 100.0, 2)
                if original_bytes
                else 0.0,
                "bits_per_character": round((compressed_bytes * 8) / original_chars, 4),
                "encode_ms": round(encode_s * 1000.0, 3),
                "decode_ms": round(decode_s * 1000.0, 3),
                "encode_mib_s": round(_throughput_mib(original_bytes, encode_s), 3),
                "decode_mib_s": round(_throughput_mib(original_bytes, decode_s), 3),
                "round_trip_ok": True,
            }
        )

    results.sort(key=lambda item: item["compressed_bytes"])
    return {
        "original_bytes": original_bytes,
        "original_chars": len(text),
        "results": results,
        "winner": results[0]["codec"] if results else None,
    }
