"""Benchmark matrix loader and execution engine."""

from __future__ import annotations

import itertools
import json
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from ragbench.chunkers import build_chunker
from ragbench.embedders import build_embedder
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
from ragbench.models import (
    BenchmarkReport,
    Document,
    EvalQuery,
    ExperimentConfig,
    ExperimentResult,
    QueryTrace,
    RetrievedChunk,
)
from ragbench.retrievers import build_retriever


def load_corpus(corpus_dir: str | Path) -> list[Document]:
    base = Path(corpus_dir)
    if not base.exists():
        raise FileNotFoundError(f"Corpus directory not found: {base}")

    docs: list[Document] = []
    for path in sorted(base.rglob("*")):
        if path.is_file() and path.suffix.lower() in {".md", ".txt"}:
            content = path.read_text(encoding="utf-8")
            doc_id = path.stem
            first_line = next((ln.strip("# ").strip() for ln in content.splitlines() if ln.strip()), doc_id)
            docs.append(
                Document(
                    doc_id=doc_id,
                    title=first_line,
                    content=content,
                    source_path=str(path),
                )
            )
    if not docs:
        raise ValueError(f"No .md or .txt documents found in {base}")
    return docs


def load_eval_queries(eval_file: str | Path) -> list[EvalQuery]:
    path = Path(eval_file)
    if not path.exists():
        raise FileNotFoundError(f"Eval file not found: {path}")
    raw = json.loads(path.read_text(encoding="utf-8"))
    queries: list[EvalQuery] = []
    for idx, item in enumerate(raw):
        queries.append(
            EvalQuery(
                query_id=item.get("query_id", f"q{idx + 1:02d}"),
                query=item["query"],
                relevant_doc_ids=list(item["relevant_doc_ids"]),
                expected_keywords=list(item.get("expected_keywords", [])),
                category=item.get("category", "general"),
            )
        )
    return queries


def expand_experiment_grid(config_data: dict[str, Any]) -> list[ExperimentConfig]:
    """Expand explicit `experiments` list or cartesian `grid` specification."""
    if "experiments" in config_data:
        return [ExperimentConfig(**exp) for exp in config_data["experiments"]]

    grid = config_data["grid"]
    chunkers = grid.get("chunkers", ["recursive"])
    chunk_sizes = grid.get("chunk_sizes", [256])
    overlap_ratio = float(grid.get("overlap_ratio", 0.15))
    overlaps = grid.get("chunk_overlaps")
    embedders = grid.get("embedders", ["local-hash-256"])
    retrievers = grid.get("retrievers", ["dense"])
    top_ks = grid.get("top_k", [5])
    retriever_params = grid.get("retriever_params", {})

    configs: list[ExperimentConfig] = []
    seen_bm25_keys: set[tuple[str, int, int, int]] = set()

    for ch, csize, emb, ret, top_k in itertools.product(chunkers, chunk_sizes, embedders, retrievers, top_ks):
        overlap = int(overlaps[0]) if overlaps else max(0, int(csize * overlap_ratio))
        if overlap >= csize:
            overlap = max(0, csize // 4)
        # BM25 is embedder-agnostic: avoid redundant duplicate runs across embedders
        if ret == "bm25":
            key = (ch, csize, overlap, top_k)
            if key in seen_bm25_keys:
                continue
            seen_bm25_keys.add(key)
            emb_label = "none (lexical)"
        else:
            emb_label = emb

        name = f"{ch}_{csize}t_{ret}_{emb_label.split()[0]}_k{top_k}"
        configs.append(
            ExperimentConfig(
                name=name,
                chunker=ch,
                chunk_size=int(csize),
                chunk_overlap=overlap,
                embedder=emb if ret != "bm25" else "local-hash-128",
                retriever=ret,
                top_k=int(top_k),
                retriever_params=dict(retriever_params.get(ret, {})),
            )
        )
    return configs


def run_single_experiment(
    config: ExperimentConfig,
    docs: list[Document],
    queries: list[EvalQuery],
) -> ExperimentResult:
    chunker = build_chunker(config.chunker, config.chunk_size, config.chunk_overlap)
    embedder = build_embedder(config.embedder)
    retriever = build_retriever(config.retriever, embedder, config.retriever_params)

    t0 = time.perf_counter()
    chunks = chunker.chunk_corpus(docs)
    index_tokens = retriever.index(chunks)
    indexing_time_ms = (time.perf_counter() - t0) * 1000.0
    indexing_cost_usd = embedder.estimate_cost(index_tokens) if config.retriever != "bm25" else 0.0

    traces: list[QueryTrace] = []
    latencies: list[float] = []
    total_query_cost = 0.0

    for eq in queries:
        q_start = time.perf_counter()
        results, q_tokens = retriever.retrieve(eq.query, config.top_k)
        q_latency_ms = (time.perf_counter() - q_start) * 1000.0
        q_cost = embedder.estimate_cost(q_tokens) if config.retriever != "bm25" else 0.0

        retrieved_doc_ids = [chunk.doc_id for chunk, _ in results]
        retrieved_texts = [chunk.text for chunk, _ in results]

        rec = recall_at_k(retrieved_doc_ids, eq.relevant_doc_ids)
        prec = precision_at_k(retrieved_doc_ids, eq.relevant_doc_ids)
        mrr = reciprocal_rank(retrieved_doc_ids, eq.relevant_doc_ids)
        ndcg = ndcg_at_k(retrieved_doc_ids, eq.relevant_doc_ids)
        hit = hit_at_k(retrieved_doc_ids, eq.relevant_doc_ids)
        kw_cov = keyword_coverage(retrieved_texts, eq.expected_keywords)

        latencies.append(q_latency_ms)
        total_query_cost += q_cost

        traces.append(
            QueryTrace(
                query_id=eq.query_id,
                query=eq.query,
                category=eq.category,
                relevant_doc_ids=eq.relevant_doc_ids,
                retrieved=[
                    RetrievedChunk(
                        chunk_id=ch.chunk_id,
                        doc_id=ch.doc_id,
                        score=round(float(sc), 5),
                        text_preview=ch.text[:220].replace("\n", " "),
                    )
                    for ch, sc in results
                ],
                recall_at_k=rec,
                precision_at_k=prec,
                mrr=mrr,
                ndcg_at_k=ndcg,
                hit_at_k=hit,
                keyword_coverage=kw_cov,
                latency_ms=q_latency_ms,
                query_cost_usd=q_cost,
            )
        )

    n_q = max(1, len(traces))
    avg_chunk_tokens = (sum(c.token_count for c in chunks) / len(chunks)) if chunks else 0.0
    cost_per_1k = (total_query_cost / n_q) * 1000.0

    # Display clean embedder label for pure lexical BM25
    effective_config = config
    if config.retriever == "bm25":
        effective_config = ExperimentConfig(
            name=config.name,
            chunker=config.chunker,
            chunk_size=config.chunk_size,
            chunk_overlap=config.chunk_overlap,
            embedder="none (BM25)",
            retriever=config.retriever,
            top_k=config.top_k,
            retriever_params=config.retriever_params,
        )

    return ExperimentResult(
        config=effective_config,
        num_chunks=len(chunks),
        avg_chunk_tokens=avg_chunk_tokens,
        indexing_time_ms=indexing_time_ms,
        indexing_cost_usd=indexing_cost_usd,
        mean_recall_at_k=sum(t.recall_at_k for t in traces) / n_q,
        mean_precision_at_k=sum(t.precision_at_k for t in traces) / n_q,
        mean_mrr=sum(t.mrr for t in traces) / n_q,
        mean_ndcg_at_k=sum(t.ndcg_at_k for t in traces) / n_q,
        hit_rate_at_k=sum(t.hit_at_k for t in traces) / n_q,
        mean_keyword_coverage=sum(t.keyword_coverage for t in traces) / n_q,
        p50_latency_ms=percentile(latencies, 50),
        p95_latency_ms=percentile(latencies, 95),
        mean_latency_ms=sum(latencies) / n_q,
        cost_per_1k_queries_usd=cost_per_1k,
        traces=traces,
    )


def run_benchmark(config_path: str | Path) -> BenchmarkReport:
    cfg_path = Path(config_path)
    raw_cfg = json.loads(cfg_path.read_text(encoding="utf-8"))

    # Resolve corpus and eval paths relative to config directory or CWD
    def _resolve(rel: str) -> Path:
        p = Path(rel)
        if p.exists():
            return p
        alt = cfg_path.parent / rel
        return alt if alt.exists() else p

    corpus_dir = _resolve(raw_cfg["corpus_dir"])
    eval_file = _resolve(raw_cfg["eval_file"])

    docs = load_corpus(corpus_dir)
    queries = load_eval_queries(eval_file)
    experiments = expand_experiment_grid(raw_cfg)

    results = [run_single_experiment(exp, docs, queries) for exp in experiments]

    # Mark Pareto frontier (maximize Recall@K, minimize p95 latency)
    pareto_flags = mark_pareto_frontier([(r.mean_recall_at_k, r.p95_latency_ms) for r in results])
    for res, is_opt in zip(results, pareto_flags):
        res.pareto_optimal = is_opt

    # Sort best-first by NDCG@K, then Recall@K, then lower latency
    results.sort(
        key=lambda r: (r.mean_ndcg_at_k, r.mean_recall_at_k, r.mean_mrr, -r.p95_latency_ms),
        reverse=True,
    )

    now = datetime.now(timezone.utc)
    return BenchmarkReport(
        run_id=f"run_{now.strftime('%Y%m%d_%H%M%S')}",
        created_at=now.isoformat(),
        corpus_dir=str(corpus_dir),
        eval_file=str(eval_file),
        num_documents=len(docs),
        num_queries=len(queries),
        results=results,
    )
