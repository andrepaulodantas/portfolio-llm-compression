"""Tests for the BPE-style token estimator."""

from app.core.tokenizer import count_tokens, tokenize


def test_empty_text_has_zero_tokens() -> None:
    assert count_tokens("") == 0


def test_common_english_sentence_is_nonzero() -> None:
    text = "The quick brown fox jumps over the lazy dog."
    assert count_tokens(text) >= 8
    assert tokenize(text)


def test_longer_text_has_more_tokens() -> None:
    short = "Token compression reduces prompt cost."
    long = short + " " + short + " Additional context about retrieval and ranking."
    assert count_tokens(long) > count_tokens(short)


def test_numbers_and_identifiers_are_counted() -> None:
    text = "order_id=ord_91822 amount_minor=129900"
    assert count_tokens(text) >= 4
