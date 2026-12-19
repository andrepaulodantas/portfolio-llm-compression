"""BPE-style token estimator that runs fully offline on CPU.

The estimator follows GPT-style pretokenization, then splits rare or long
pieces into subword units. It is an approximation of production BPE counts,
not a drop-in replacement for a vendor tokenizer.
"""

from __future__ import annotations

import re
from functools import lru_cache

PRETOKEN_RE = re.compile(
    r"""'(?:[sS]|[tT]|[rR][eE]|[vV][eE]|[mM]|[lL][lL]|[dD])"""
    r"""| ?[A-Za-z]+| ?[0-9]+| ?[^\sA-Za-z0-9]+|\s+(?!\S)|\s+"""
)

COMMON_WORDS = {
    "a", "an", "the", "and", "or", "but", "if", "then", "else", "when", "while",
    "for", "to", "of", "in", "on", "at", "by", "from", "with", "as", "is", "are",
    "was", "were", "be", "been", "being", "have", "has", "had", "do", "does",
    "did", "will", "would", "can", "could", "should", "may", "might", "must",
    "this", "that", "these", "those", "it", "its", "they", "them", "their",
    "we", "our", "you", "your", "he", "she", "his", "her", "not", "no", "yes",
    "all", "any", "each", "few", "more", "most", "other", "some", "such",
    "only", "own", "same", "so", "than", "too", "very", "just", "into", "over",
    "after", "before", "between", "under", "again", "further", "once", "here",
    "there", "where", "why", "how", "about", "against", "during", "without",
    "through", "because", "until", "above", "below", "up", "down", "out", "off",
    "data", "model", "token", "tokens", "prompt", "context", "system", "user",
    "input", "output", "error", "info", "warn", "debug", "request", "response",
    "service", "server", "client", "query", "result", "value", "index", "count",
}

COMMON_AFFIXES = (
    "tion", "sion", "ment", "ness", "able", "ible", "ally", "ingly", "edly",
    "ous", "ive", "ize", "ise", "ing", "ers", "ies", "ied", "est", "ful",
    "less", "ship", "ward", "wise", "pre", "pro", "anti", "inter", "trans",
    "over", "under", "sub", "non", "un", "re", "dis", "mis", "out",
)


def _split_rare_word(word: str) -> int:
    """Estimate subword count for a rare alphabetic token."""
    remaining = word.lower()
    pieces = 0
    while remaining:
        matched = False
        for affix in COMMON_AFFIXES:
            if remaining.startswith(affix) and len(remaining) > len(affix) + 1:
                pieces += 1
                remaining = remaining[len(affix) :]
                matched = True
                break
            if remaining.endswith(affix) and len(remaining) > len(affix) + 1:
                pieces += 1
                remaining = remaining[: -len(affix)]
                matched = True
                break
        if matched:
            continue
        take = 4 if len(remaining) > 4 else len(remaining)
        pieces += 1
        remaining = remaining[take:]
    return max(1, pieces)


def estimate_piece_tokens(piece: str) -> int:
    """Return the BPE-style token count for one pretoken."""
    if not piece:
        return 0
    stripped = piece[1:] if piece.startswith(" ") else piece
    if not stripped:
        return 1
    if stripped.isdigit():
        return max(1, (len(stripped) + 2) // 3)
    if stripped.isalpha():
        lower = stripped.lower()
        if lower in COMMON_WORDS or len(lower) <= 4:
            return 1
        return _split_rare_word(lower)
    if stripped.isalnum():
        return max(1, (len(stripped) + 3) // 4)
    return max(1, len(stripped))


@lru_cache(maxsize=256)
def count_tokens(text: str) -> int:
    """Estimate the number of BPE-style tokens in ``text``."""
    if not text:
        return 0
    total = 0
    for match in PRETOKEN_RE.finditer(text):
        total += estimate_piece_tokens(match.group(0))
    leftover = PRETOKEN_RE.sub("", text)
    if leftover:
        total += max(1, len(leftover))
    return total


def tokenize(text: str) -> list[str]:
    """Return pretokens for inspection and tests."""
    return [match.group(0) for match in PRETOKEN_RE.finditer(text)]
