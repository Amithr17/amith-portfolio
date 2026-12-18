"""Lightweight, in-process TF-IDF retrieval. No model server or embedding API required."""
from __future__ import annotations

import math
import re
from collections import Counter
from typing import Any

STOP_WORDS = {
    "a", "about", "above", "after", "again", "against", "all", "am", "an", "and", "any", "are", "as", "at", "be", "because", "been", "before", "being", "below", "between", "both", "but", "by", "can", "could", "did", "do", "does", "doing", "down", "during", "each", "few", "for", "from", "further", "had", "has", "have", "having", "he", "her", "here", "hers", "him", "his", "how", "i", "if", "in", "into", "is", "it", "its", "itself", "just", "me", "more", "most", "my", "no", "nor", "not", "of", "off", "on", "once", "only", "or", "other", "our", "out", "over", "own", "same", "she", "should", "so", "some", "such", "than", "that", "the", "their", "them", "then", "there", "these", "they", "this", "those", "through", "to", "too", "under", "until", "up", "very", "was", "we", "were", "what", "when", "where", "which", "while", "who", "whom", "why", "will", "with", "would", "you", "your", "also", "using", "use", "used", "may", "etc"
}


def tokenize(text: str) -> list[str]:
    tokens = re.findall(r"[a-zA-Z][a-zA-Z0-9+#._/-]{1,}", text.lower())
    return [token for token in tokens if token not in STOP_WORDS and not token.isdigit()]


def _vectorise(tokens: list[str], idf: dict[str, float]) -> dict[str, float]:
    counts = Counter(tokens)
    if not counts:
        return {}
    weighted = {
        term: (1.0 + math.log(count)) * idf.get(term, 0.0)
        for term, count in counts.items()
        if idf.get(term, 0.0) > 0
    }
    norm = math.sqrt(sum(value * value for value in weighted.values()))
    if norm == 0:
        return {}
    return {term: value / norm for term, value in weighted.items()}


def build_index(chunks: list[dict[str, Any]]) -> dict[str, Any]:
    """Build an in-memory TF-IDF index for uploaded text chunks."""
    if not chunks:
        raise ValueError("No document sections are available to index.")

    tokenised = [tokenize(item.get("text", "")) for item in chunks]
    document_frequency: Counter[str] = Counter()
    for tokens in tokenised:
        document_frequency.update(set(tokens))

    total_documents = max(len(chunks), 1)
    idf = {
        term: math.log(1.0 + (total_documents / (1.0 + frequency))) + 1.0
        for term, frequency in document_frequency.items()
    }
    vectors = [_vectorise(tokens, idf) for tokens in tokenised]
    return {"idf": idf, "vectors": vectors, "document_count": len(chunks)}


def retrieve(
    query: str,
    chunks: list[dict[str, Any]],
    index: dict[str, Any] | None,
    top_k: int = 5,
) -> list[dict[str, Any]]:
    """Return the most relevant chunks ranked by cosine similarity."""
    if not chunks or not index:
        return []
    idf = index.get("idf", {})
    query_vector = _vectorise(tokenize(query), idf)
    if not query_vector:
        return []

    scored: list[tuple[float, int]] = []
    for position, document_vector in enumerate(index.get("vectors", [])):
        score = sum(weight * document_vector.get(term, 0.0) for term, weight in query_vector.items())
        scored.append((score, position))

    scored.sort(key=lambda pair: pair[0], reverse=True)
    results: list[dict[str, Any]] = []
    for score, position in scored[: max(1, top_k)]:
        item = dict(chunks[position])
        item["metadata"] = dict(item.get("metadata", {}))
        item["score"] = round(float(score), 4)
        results.append(item)
    return results


def keyword_counts(chunks: list[dict[str, Any]], limit: int = 30) -> list[tuple[str, int]]:
    counts: Counter[str] = Counter()
    for chunk in chunks:
        counts.update(tokenize(chunk.get("text", "")))
    return counts.most_common(limit)
