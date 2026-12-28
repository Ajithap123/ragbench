"""Core data models for RAGBench experiments, traces, and benchmark reports."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(slots=True)
class Document:
    doc_id: str
    title: str
    content: str
    source_path: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class Chunk:
    chunk_id: str
    doc_id: str
    text: str
    index: int
    start_char: int
    end_char: int
    token_count: int
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class EvalQuery:
    query_id: str
    query: str
    relevant_doc_ids: list[str]
    expected_keywords: list[str] = field(default_factory=list)
    category: str = "general"


@dataclass(slots=True)
class ExperimentConfig:
    name: str
    chunker: str
    chunk_size: int
    chunk_overlap: int
    embedder: str
    retriever: str
    top_k: int = 5
    retriever_params: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class RetrievedChunk:
    chunk_id: str
    doc_id: str
    score: float
    text_preview: str


@dataclass(slots=True)
class QueryTrace:
    query_id: str
    query: str
    category: str
    relevant_doc_ids: list[str]
    retrieved: list[RetrievedChunk]
    recall_at_k: float
    precision_at_k: float
    mrr: float
    ndcg_at_k: float
    hit_at_k: float
    keyword_coverage: float
    latency_ms: float
    query_cost_usd: float

    def to_dict(self) -> dict[str, Any]:
        return {
            "query_id": self.query_id,
            "query": self.query,
            "category": self.category,
            "relevant_doc_ids": self.relevant_doc_ids,
            "retrieved": [asdict(r) for r in self.retrieved],
            "recall_at_k": round(self.recall_at_k, 4),
            "precision_at_k": round(self.precision_at_k, 4),
            "mrr": round(self.mrr, 4),
            "ndcg_at_k": round(self.ndcg_at_k, 4),
            "hit_at_k": round(self.hit_at_k, 4),
            "keyword_coverage": round(self.keyword_coverage, 4),
            "latency_ms": round(self.latency_ms, 3),
            "query_cost_usd": round(self.query_cost_usd, 8),
        }


@dataclass(slots=True)
class ExperimentResult:
    config: ExperimentConfig
    num_chunks: int
    avg_chunk_tokens: float
    indexing_time_ms: float
    indexing_cost_usd: float
    mean_recall_at_k: float
    mean_precision_at_k: float
    mean_mrr: float
    mean_ndcg_at_k: float
    hit_rate_at_k: float
    mean_keyword_coverage: float
    p50_latency_ms: float
    p95_latency_ms: float
    mean_latency_ms: float
    cost_per_1k_queries_usd: float
    pareto_optimal: bool = False
    traces: list[QueryTrace] = field(default_factory=list)

    def summary_dict(self) -> dict[str, Any]:
        return {
            "name": self.config.name,
            "chunker": self.config.chunker,
            "chunk_size": self.config.chunk_size,
            "chunk_overlap": self.config.chunk_overlap,
            "embedder": self.config.embedder,
            "retriever": self.config.retriever,
            "top_k": self.config.top_k,
            "num_chunks": self.num_chunks,
            "avg_chunk_tokens": round(self.avg_chunk_tokens, 1),
            "indexing_time_ms": round(self.indexing_time_ms, 2),
            "indexing_cost_usd": round(self.indexing_cost_usd, 6),
            "recall_at_k": round(self.mean_recall_at_k, 4),
            "precision_at_k": round(self.mean_precision_at_k, 4),
            "mrr": round(self.mean_mrr, 4),
            "ndcg_at_k": round(self.mean_ndcg_at_k, 4),
            "hit_rate_at_k": round(self.hit_rate_at_k, 4),
            "keyword_coverage": round(self.mean_keyword_coverage, 4),
            "p50_latency_ms": round(self.p50_latency_ms, 3),
            "p95_latency_ms": round(self.p95_latency_ms, 3),
            "mean_latency_ms": round(self.mean_latency_ms, 3),
            "cost_per_1k_queries_usd": round(self.cost_per_1k_queries_usd, 6),
            "pareto_optimal": self.pareto_optimal,
        }

    def to_dict(self) -> dict[str, Any]:
        data = self.summary_dict()
        data["config"] = self.config.to_dict()
        data["traces"] = [t.to_dict() for t in self.traces]
        return data


@dataclass(slots=True)
class BenchmarkReport:
    run_id: str
    created_at: str
    corpus_dir: str
    eval_file: str
    num_documents: int
    num_queries: int
    results: list[ExperimentResult]

    def to_dict(self) -> dict[str, Any]:
        return {
            "run_id": self.run_id,
            "created_at": self.created_at,
            "corpus_dir": self.corpus_dir,
            "eval_file": self.eval_file,
            "num_documents": self.num_documents,
            "num_queries": self.num_queries,
            "results": [r.to_dict() for r in self.results],
        }
