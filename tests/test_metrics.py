from ragbench.metrics import (
    hit_at_k,
    keyword_coverage,
    mark_pareto_frontier,
    ndcg_at_k,
    percentile,
    precision_at_k,
    recall_at_k,
    reciprocal_rank,
)


def test_ir_metrics_exact_values():
    retrieved = ["d2", "d1", "d1", "d3"]
    relevant = ["d1", "d4"]

    assert recall_at_k(retrieved, relevant) == 0.5
    assert precision_at_k(retrieved, relevant) == 0.5
    assert hit_at_k(retrieved, relevant) == 1.0
    assert reciprocal_rank(retrieved, relevant) == 0.5
    # Deduplicated binary NDCG should not double-count d1
    ndcg = ndcg_at_k(retrieved, relevant)
    assert 0.35 < ndcg < 0.45


def test_keyword_coverage_case_insensitive():
    assert keyword_coverage(["Bloom Filter blocks misses"], ["bloom filter", "sstable"]) == 0.5


def test_percentile_interpolation():
    assert percentile([10.0, 20.0, 30.0, 40.0], 50) == 25.0
    assert percentile([10.0, 20.0, 30.0, 40.0], 95) == 38.5


def test_pareto_frontier():
    # (recall, latency): point 0 dominates point 1; point 2 is faster with slightly lower recall
    pts = [(0.9, 5.0), (0.8, 6.0), (0.85, 2.0)]
    assert mark_pareto_frontier(pts) == [True, False, True]
