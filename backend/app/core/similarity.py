"""Lexical semantic-retention metrics based on TF-IDF cosine similarity."""

from __future__ import annotations

import math
import re
from collections import Counter

WORD_RE = re.compile(r"[A-Za-z0-9_]+")


def word_tokens(text: str) -> list[str]:
    """Lowercase alphanumeric tokens used by TF-IDF and overlap metrics."""
    return WORD_RE.findall(text.lower())


def _tfidf_vector(tokens: list[str], idf: dict[str, float]) -> dict[str, float]:
    counts = Counter(tokens)
    if not counts:
        return {}
    max_tf = max(counts.values())
    return {
        term: (0.5 + 0.5 * (freq / max_tf)) * idf.get(term, 0.0)
        for term, freq in counts.items()
    }


def cosine_similarity(vec_a: dict[str, float], vec_b: dict[str, float]) -> float:
    """Cosine similarity between two sparse vectors."""
    if not vec_a or not vec_b:
        return 0.0
    keys = set(vec_a) | set(vec_b)
    dot = sum(vec_a.get(key, 0.0) * vec_b.get(key, 0.0) for key in keys)
    norm_a = math.sqrt(sum(value * value for value in vec_a.values()))
    norm_b = math.sqrt(sum(value * value for value in vec_b.values()))
    if norm_a == 0.0 or norm_b == 0.0:
        return 0.0
    return max(0.0, min(1.0, dot / (norm_a * norm_b)))


def tfidf_cosine(original: str, compressed: str) -> float:
    """Compute TF-IDF cosine similarity between original and compressed text."""
    docs = [word_tokens(original), word_tokens(compressed)]
    df: Counter[str] = Counter()
    for tokens in docs:
        df.update(set(tokens))
    n_docs = 2
    idf = {term: math.log((1 + n_docs) / (1 + freq)) + 1.0 for term, freq in df.items()}
    return cosine_similarity(_tfidf_vector(docs[0], idf), _tfidf_vector(docs[1], idf))


def jaccard_similarity(original: str, compressed: str) -> float:
    """Token-set Jaccard overlap used as a secondary retention signal."""
    left = set(word_tokens(original))
    right = set(word_tokens(compressed))
    if not left and not right:
        return 1.0
    if not left or not right:
        return 0.0
    return len(left & right) / len(left | right)
