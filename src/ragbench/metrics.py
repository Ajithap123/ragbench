"""Information Retrieval, Context Coverage, Latency Percentile, and Pareto Metrics."""

from __future__ import annotations

import math


def recall_at_k(retrieved_doc_ids: list[str], relevant_doc_ids: list[str]) -> float:
    if not relevant_doc_ids:
        return 0.0
    rel_set = set(relevant_doc_ids)
    hits = len(set(retrieved_doc_ids) & rel_set)
    return hits / len(rel_set)


def precision_at_k(retrieved_doc_ids: list[str], relevant_doc_ids: list[str]) -> float:
    if not retrieved_doc_ids:
        return 0.0
    rel_set = set(relevant_doc_ids)
    hits = sum(1 for doc_id in retrieved_doc_ids if doc_id in rel_set)
    return hits / len(retrieved_doc_ids)


def hit_at_k(retrieved_doc_ids: list[str], relevant_doc_ids: list[str]) -> float:
    rel_set = set(relevant_doc_ids)
    return 1.0 if any(doc_id in rel_set for doc_id in retrieved_doc_ids) else 0.0


def reciprocal_rank(retrieved_doc_ids: list[str], relevant_doc_ids: list[str]) -> float:
    rel_set = set(relevant_doc_ids)
    for idx, doc_id in enumerate(retrieved_doc_ids, start=1):
        if doc_id in rel_set:
            return 1.0 / idx
    return 0.0


def ndcg_at_k(retrieved_doc_ids: list[str], relevant_doc_ids: list[str]) -> float:
    """Binary-relevance NDCG@K deduplicating repeated chunks from the same document."""
    rel_set = set(relevant_doc_ids)
    if not rel_set or not retrieved_doc_ids:
        return 0.0

    dcg = 0.0
    seen_relevant: set[str] = set()
    for rank, doc_id in enumerate(retrieved_doc_ids, start=1):
        if doc_id in rel_set and doc_id not in seen_relevant:
            dcg += 1.0 / math.log2(rank + 1)
            seen_relevant.add(doc_id)

    ideal_hits = min(len(rel_set), len(retrieved_doc_ids))
    idcg = sum(1.0 / math.log2(rank + 1) for rank in range(1, ideal_hits + 1))
    return (dcg / idcg) if idcg > 0 else 0.0


def keyword_coverage(retrieved_texts: list[str], expected_keywords: list[str]) -> float:
    """Fraction of expected answer keywords present in the concatenated retrieved context."""
    if not expected_keywords:
        return 1.0
    combined = " ".join(retrieved_texts).lower()
    found = sum(1 for kw in expected_keywords if kw.lower() in combined)
    return found / len(expected_keywords)


def percentile(values: list[float], pct: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    if len(ordered) == 1:
        return ordered[0]
    k = (len(ordered) - 1) * (pct / 100.0)
    f = math.floor(k)
    c = math.ceil(k)
    if f == c:
        return ordered[int(k)]
    return ordered[f] * (c - k) + ordered[c] * (k - f)


def mark_pareto_frontier(points: list[tuple[float, float]]) -> list[bool]:
    """
    Mark points on the Pareto frontier maximizing recall (index 0)
    while minimizing latency (index 1).
    """
    flags: list[bool] = []
    for i, (rec_i, lat_i) in enumerate(points):
        dominated = False
        for j, (rec_j, lat_j) in enumerate(points):
            if i == j:
                continue
            if rec_j >= rec_i and lat_j <= lat_i and (rec_j > rec_i or lat_j < lat_i):
                dominated = True
                break
        flags.append(not dominated)
    return flags
