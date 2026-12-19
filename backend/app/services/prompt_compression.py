"""CPU-only prompt and context compression strategies."""

from __future__ import annotations

import math
import re
import time
from collections import Counter

from app.core.config import settings
from app.core.similarity import jaccard_similarity, tfidf_cosine, word_tokens
from app.core.tokenizer import count_tokens

SENTENCE_RE = re.compile(r"(?<=[.!?])\s+|\n+")
CODE_SPAN_RE = re.compile(r"`[^`]+`")
URL_RE = re.compile(r"https?://\S+")
IDENTIFIER_RE = re.compile(r"\b(?:[A-Za-z]+_[A-Za-z0-9_]+|[a-z]+[A-Z][A-Za-z0-9]*|[A-Z]{2,}[A-Z0-9_]*)\b")

STOPWORDS = {
    "a", "an", "the", "and", "or", "but", "if", "then", "so", "because", "as",
    "of", "at", "by", "for", "with", "about", "into", "through", "during",
    "before", "after", "above", "below", "to", "from", "up", "down", "in",
    "out", "on", "off", "over", "under", "again", "further", "once", "here",
    "there", "when", "where", "why", "how", "all", "any", "both", "each",
    "few", "more", "most", "other", "some", "such", "no", "nor", "not",
    "only", "own", "same", "than", "too", "very", "can", "will", "just",
    "should", "now", "is", "are", "was", "were", "be", "been", "being",
    "have", "has", "had", "do", "does", "did", "this", "that", "these",
    "those", "it", "its", "they", "them", "their", "we", "our", "you",
    "your", "i", "me", "my", "he", "she", "his", "her",
}

FILLER_PHRASES = [
    "it is important to note that",
    "it should be emphasized that",
    "it is widely believed that",
    "as a matter of fact",
    "needless to say",
    "in order to",
    "due to the fact that",
    "at this point in time",
    "in the event that",
    "for the purpose of",
    "with regard to",
    "in terms of",
    "basically",
    "actually",
    "really",
    "quite",
    "simply",
    "very",
    "just",
]

CLAUSE_REWRITES = [
    (re.compile(r"\bin order to\b", re.I), "to"),
    (re.compile(r"\bdue to the fact that\b", re.I), "because"),
    (re.compile(r"\bin the event that\b", re.I), "if"),
    (re.compile(r"\bat this point in time\b", re.I), "now"),
    (re.compile(r"\bfor the purpose of\b", re.I), "for"),
    (re.compile(r"\bwith regard to\b", re.I), "about"),
    (re.compile(r"\bit is important to note that\s*", re.I), ""),
    (re.compile(r"\bit should be emphasized that\s*", re.I), ""),
    (re.compile(r"\bit is widely believed that\s*", re.I), ""),
    (re.compile(r"\bneedless to say,?\s*", re.I), ""),
    (re.compile(r"\bas a matter of fact,?\s*", re.I), ""),
]


def split_sentences(text: str) -> list[str]:
    """Split text into sentence-like units while keeping non-empty chunks."""
    parts = [part.strip() for part in SENTENCE_RE.split(text) if part.strip()]
    return parts or ([text.strip()] if text.strip() else [])


def _idf_scores(sentences: list[str]) -> list[dict[str, float]]:
    tokenized = [word_tokens(sentence) for sentence in sentences]
    df: Counter[str] = Counter()
    for tokens in tokenized:
        df.update(set(tokens))
    n_docs = max(1, len(sentences))
    vectors: list[dict[str, float]] = []
    for tokens in tokenized:
        counts = Counter(tokens)
        if not counts:
            vectors.append({})
            continue
        max_tf = max(counts.values())
        vector = {}
        for term, freq in counts.items():
            idf = math.log((1 + n_docs) / (1 + df[term])) + 1.0
            vector[term] = (0.5 + 0.5 * freq / max_tf) * idf
        vectors.append(vector)
    return vectors


def extractive_salience_prune(text: str, target_ratio: float) -> str:
    """Keep the highest-scoring sentences until the token budget is reached."""
    sentences = split_sentences(text)
    if not sentences:
        return ""
    original_tokens = max(1, count_tokens(text))
    budget = max(8, int(original_tokens * target_ratio))
    vectors = _idf_scores(sentences)
    scored: list[tuple[float, int, str]] = []
    for index, sentence in enumerate(sentences):
        vector = vectors[index]
        salience = sum(vector.values()) / math.sqrt(max(1, len(vector)))
        position_bonus = 0.15 if index == 0 or index == len(sentences) - 1 else 0.0
        length_penalty = 0.05 * math.log(1 + count_tokens(sentence))
        scored.append((salience + position_bonus - length_penalty, index, sentence))
    scored.sort(key=lambda item: item[0], reverse=True)

    selected: set[int] = set()
    used = 0
    for _, index, sentence in scored:
        sentence_tokens = count_tokens(sentence)
        if selected and used + sentence_tokens > budget:
            continue
        selected.add(index)
        used += sentence_tokens
        if used >= budget:
            break
    if not selected:
        selected.add(scored[0][1])
    kept = [sentences[index] for index in range(len(sentences)) if index in selected]
    return " ".join(kept)


def _protected_token(token: str, sentence_start: bool) -> bool:
    raw = token.strip(".,;:!?()[]{}\"'")
    if not raw:
        return True
    if any(char.isdigit() for char in raw):
        return True
    if "_" in raw or (any(char.isupper() for char in raw[1:]) and any(char.islower() for char in raw)):
        return True
    if raw.isupper() and len(raw) >= 2:
        return True
    if raw[0].isupper() and not sentence_start:
        return True
    if IDENTIFIER_RE.fullmatch(raw):
        return True
    return False


def stopword_filler_distill(text: str) -> str:
    """Remove stopwords and filler while preserving entities, numbers, and structure."""
    protected_spans: list[str] = []

    def _stash(match: re.Match[str]) -> str:
        protected_spans.append(match.group(0))
        return f" PROT{len(protected_spans) - 1} "

    working = CODE_SPAN_RE.sub(_stash, text)
    working = URL_RE.sub(_stash, working)

    distilled_lines: list[str] = []
    for line in working.splitlines():
        if not line.strip():
            distilled_lines.append("")
            continue
        pieces = re.findall(r"\s+|[A-Za-z0-9_]+|[^\sA-Za-z0-9_]", line)
        kept: list[str] = []
        sentence_start = True
        for piece in pieces:
            if piece.isspace():
                if kept and not kept[-1].isspace():
                    kept.append(" ")
                continue
            if re.fullmatch(r"[A-Za-z0-9_]+", piece):
                lower = piece.lower()
                if piece.startswith("PROT") and piece[4:].isdigit():
                    kept.append(piece)
                    sentence_start = False
                    continue
                if _protected_token(piece, sentence_start):
                    kept.append(piece)
                    sentence_start = False
                    continue
                if lower in STOPWORDS or lower in {phrase for phrase in FILLER_PHRASES if " " not in phrase}:
                    sentence_start = False
                    continue
                kept.append(piece)
                sentence_start = False
            else:
                kept.append(piece)
                if piece in ".!?":
                    sentence_start = True
        cleaned = "".join(kept)
        cleaned = re.sub(r"\s+([,.;:!?])", r"\1", cleaned)
        cleaned = re.sub(r"\s{2,}", " ", cleaned).strip()
        distilled_lines.append(cleaned)

    result = "\n".join(distilled_lines)
    result = re.sub(r"\n{3,}", "\n\n", result).strip()
    for index, span in enumerate(protected_spans):
        result = result.replace(f"PROT{index}", span)
    return result


def _normalize_sentence(sentence: str) -> str:
    return re.sub(r"\s+", " ", sentence.strip().lower())


def key_fact_compact(text: str, target_ratio: float) -> str:
    """Deduplicate near-copy sentences and compact verbose clauses."""
    sentences = split_sentences(text)
    unique: list[str] = []
    seen_norm: set[str] = set()
    for sentence in sentences:
        rewritten = sentence
        for pattern, replacement in CLAUSE_REWRITES:
            rewritten = pattern.sub(replacement, rewritten)
        rewritten = re.sub(r"\s{2,}", " ", rewritten).strip(" ,")
        if not rewritten:
            continue
        norm = _normalize_sentence(rewritten)
        if norm in seen_norm:
            continue
        duplicate = False
        tokens = set(word_tokens(rewritten))
        for existing in unique:
            existing_tokens = set(word_tokens(existing))
            if not tokens or not existing_tokens:
                continue
            overlap = len(tokens & existing_tokens) / len(tokens | existing_tokens)
            if overlap >= 0.82:
                duplicate = True
                break
        if duplicate:
            continue
        seen_norm.add(norm)
        unique.append(rewritten)

    compacted = " ".join(unique)
    if count_tokens(compacted) <= max(8, int(count_tokens(text) * target_ratio)):
        return compacted
    return extractive_salience_prune(compacted, target_ratio)


STRATEGIES = {
    "extractive_salience": {
        "id": "extractive_salience",
        "name": "Extractive Salience Pruning",
        "summary": "Scores sentences with TF-IDF salience and keeps the strongest units in original order.",
    },
    "stopword_distill": {
        "id": "stopword_distill",
        "name": "Token-Aware Stopword & Filler Distillation",
        "summary": "Drops stopwords and filler while preserving entities, numbers, identifiers, and structure.",
    },
    "key_fact_compact": {
        "id": "key_fact_compact",
        "name": "Structured Key-Fact Compaction",
        "summary": "Deduplicates near-copy sentences and rewrites verbose clauses into compact facts.",
    },
}


def _metrics(original: str, compressed: str, latency_ms: float) -> dict[str, float | int]:
    original_tokens = count_tokens(original)
    compressed_tokens = count_tokens(compressed)
    reduction = 0.0 if original_tokens == 0 else (1.0 - compressed_tokens / original_tokens) * 100.0
    saved_tokens = max(0, original_tokens - compressed_tokens)
    cost_per_request = saved_tokens / 1_000_000 * settings.reference_usd_per_million_tokens
    return {
        "original_tokens": original_tokens,
        "compressed_tokens": compressed_tokens,
        "token_reduction_pct": round(reduction, 2),
        "cost_savings_usd_per_1k_requests": round(cost_per_request * settings.default_request_volume, 6),
        "latency_ms": round(latency_ms, 3),
        "semantic_retention": round(tfidf_cosine(original, compressed), 4),
        "jaccard_overlap": round(jaccard_similarity(original, compressed), 4),
        "original_chars": len(original),
        "compressed_chars": len(compressed),
    }


def compress_prompt(text: str, target_ratio: float = 0.55, strategies: list[str] | None = None) -> dict:
    """Run one or more compression strategies and return live metrics."""
    selected = strategies or list(STRATEGIES)
    unknown = [item for item in selected if item not in STRATEGIES]
    if unknown:
        raise ValueError(f"Unknown strategies: {', '.join(unknown)}")

    results = []
    for strategy_id in selected:
        started = time.perf_counter()
        if strategy_id == "extractive_salience":
            compressed = extractive_salience_prune(text, target_ratio)
        elif strategy_id == "stopword_distill":
            compressed = stopword_filler_distill(text)
        else:
            compressed = key_fact_compact(text, target_ratio)
        latency_ms = (time.perf_counter() - started) * 1000.0
        results.append(
            {
                "strategy": STRATEGIES[strategy_id],
                "compressed_text": compressed,
                "metrics": _metrics(text, compressed, latency_ms),
            }
        )
    return {
        "original_text": text,
        "original_tokens": count_tokens(text),
        "target_ratio": target_ratio,
        "reference_usd_per_million_tokens": settings.reference_usd_per_million_tokens,
        "results": results,
    }
