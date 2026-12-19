"""Tests for prompt compression strategies and metrics."""

from app.services.prompt_compression import compress_prompt
from app.services.samples import PROMPT_SAMPLES


def test_all_strategies_reduce_or_preserve_tokens() -> None:
    text = PROMPT_SAMPLES["rag-context"]["text"]
    payload = compress_prompt(text, target_ratio=0.5)
    assert payload["original_tokens"] > 50
    assert len(payload["results"]) == 3
    for result in payload["results"]:
        metrics = result["metrics"]
        assert result["compressed_text"]
        assert metrics["compressed_tokens"] <= metrics["original_tokens"]
        assert 0.0 <= metrics["semantic_retention"] <= 1.0
        assert metrics["latency_ms"] >= 0
        assert metrics["token_reduction_pct"] >= 0


def test_extractive_pruning_respects_budget_approximately() -> None:
    text = PROMPT_SAMPLES["research-abstract"]["text"]
    payload = compress_prompt(text, target_ratio=0.4, strategies=["extractive_salience"])
    metrics = payload["results"][0]["metrics"]
    assert metrics["compressed_tokens"] < metrics["original_tokens"]
    assert metrics["semantic_retention"] > 0.4


def test_stopword_distill_keeps_identifiers_and_numbers() -> None:
    text = PROMPT_SAMPLES["system-log"]["text"]
    payload = compress_prompt(text, strategies=["stopword_distill"])
    compressed = payload["results"][0]["compressed_text"]
    assert "ord_91822" in compressed
    assert "NX-4411" in compressed
    assert "15000" in compressed or "bx-2201" in compressed


def test_unknown_strategy_raises() -> None:
    try:
        compress_prompt("hello world", strategies=["not-a-strategy"])
        raise AssertionError("Expected ValueError")
    except ValueError as exc:
        assert "Unknown strategies" in str(exc)
