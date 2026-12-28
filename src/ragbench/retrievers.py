"""Retrieval strategies: Dense Cosine, Okapi BM25, Hybrid RRF, and MMR."""

from __future__ import annotations

import math
from abc import ABC, abstractmethod
from collections import Counter
from typing import Any

from ragbench.embedders import BaseEmbedder, tokenize_normalized
from ragbench.models import Chunk


def dot_product(a: list[float], b: list[float]) -> float:
    return sum(x * y for x, y in zip(a, b))


class BaseRetriever(ABC):
    name: str = "base"

    @abstractmethod
    def index(self, chunks: list[Chunk]) -> int:
        """Index chunks and return total embedding tokens consumed."""
        raise NotImplementedError

    @abstractmethod
    def retrieve(self, query: str, top_k: int) -> tuple[list[tuple[Chunk, float]], int]:
        """Return (ranked list of (Chunk, score), query embedding tokens consumed)."""
        raise NotImplementedError


class DenseRetriever(BaseRetriever):
    name = "dense"

    def __init__(self, embedder: BaseEmbedder) -> None:
        self.embedder = embedder
        self._chunks: list[Chunk] = []
        self._vectors: list[list[float]] = []

    def index(self, chunks: list[Chunk]) -> int:
        self._chunks = chunks
        texts = [c.text for c in chunks]
        self.embedder.fit(texts)
        self._vectors, tokens = self.embedder.embed_texts(texts)
        return tokens

    def retrieve(self, query: str, top_k: int) -> tuple[list[tuple[Chunk, float]], int]:
        q_vec, q_tokens = self.embedder.embed_query(query)
        scored = [
            (chunk, dot_product(q_vec, vec))
            for chunk, vec in zip(self._chunks, self._vectors)
        ]
        scored.sort(key=lambda item: item[1], reverse=True)
        return scored[:top_k], q_tokens


class BM25Retriever(BaseRetriever):
    """Pure Okapi BM25 lexical retriever (zero embedding cost)."""

    name = "bm25"

    def __init__(self, k1: float = 1.5, b: float = 0.75) -> None:
        self.k1 = k1
        self.b = b
        self._chunks: list[Chunk] = []
        self._doc_freqs: list[Counter[str]] = []
        self._doc_lens: list[int] = []
        self._avg_len: float = 1.0
        self._idf: dict[str, float] = {}

    def index(self, chunks: list[Chunk]) -> int:
        self._chunks = chunks
        self._doc_freqs = []
        self._doc_lens = []
        df_counter: Counter[str] = Counter()

        for chunk in chunks:
            toks = tokenize_normalized(chunk.text)
            counts = Counter(toks)
            self._doc_freqs.append(counts)
            self._doc_lens.append(len(toks))
            for term in counts:
                df_counter[term] += 1

        n = max(1, len(chunks))
        self._avg_len = (sum(self._doc_lens) / n) if self._doc_lens else 1.0
        self._idf = {
            term: math.log((n - df + 0.5) / (df + 0.5) + 1.0)
            for term, df in df_counter.items()
        }
        return 0  # BM25 does not consume neural embedding tokens

    def retrieve(self, query: str, top_k: int) -> tuple[list[tuple[Chunk, float]], int]:
        q_terms = tokenize_normalized(query)
        scores: list[tuple[Chunk, float]] = []
        for idx, chunk in enumerate(self._chunks):
            tf_map = self._doc_freqs[idx]
            dl = self._doc_lens[idx]
            score = 0.0
            for term in q_terms:
                if term not in tf_map:
                    continue
                tf = tf_map[term]
                idf = self._idf.get(term, 0.0)
                denom = tf + self.k1 * (1.0 - self.b + self.b * (dl / max(self._avg_len, 1e-6)))
                score += idf * (tf * (self.k1 + 1.0)) / max(denom, 1e-6)
            scores.append((chunk, score))
        scores.sort(key=lambda item: item[1], reverse=True)
        return scores[:top_k], 0


class HybridRRFRetriever(BaseRetriever):
    """
    Reciprocal Rank Fusion (RRF) blending Dense semantic retrieval with Okapi BM25.
    score(d) = alpha / (rrf_k + rank_dense) + (1 - alpha) / (rrf_k + rank_bm25)
    """

    name = "hybrid_rrf"

    def __init__(
        self,
        embedder: BaseEmbedder,
        rrf_k: int = 60,
        alpha: float = 0.55,
        candidate_multiplier: int = 4,
    ) -> None:
        self.dense = DenseRetriever(embedder)
        self.bm25 = BM25Retriever()
        self.rrf_k = rrf_k
        self.alpha = alpha
        self.candidate_multiplier = candidate_multiplier
        self._chunk_map: dict[str, Chunk] = {}

    def index(self, chunks: list[Chunk]) -> int:
        self._chunk_map = {c.chunk_id: c for c in chunks}
        tokens = self.dense.index(chunks)
        self.bm25.index(chunks)
        return tokens

    def retrieve(self, query: str, top_k: int) -> tuple[list[tuple[Chunk, float]], int]:
        pool_k = max(top_k * self.candidate_multiplier, 20)
        dense_res, q_tokens = self.dense.retrieve(query, pool_k)
        bm25_res, _ = self.bm25.retrieve(query, pool_k)

        fused: dict[str, float] = {}
        for rank, (chunk, _) in enumerate(dense_res, start=1):
            fused[chunk.chunk_id] = fused.get(chunk.chunk_id, 0.0) + self.alpha / (self.rrf_k + rank)
        for rank, (chunk, _) in enumerate(bm25_res, start=1):
            fused[chunk.chunk_id] = fused.get(chunk.chunk_id, 0.0) + (1.0 - self.alpha) / (self.rrf_k + rank)

        ranked = sorted(fused.items(), key=lambda kv: kv[1], reverse=True)[:top_k]
        return [(self._chunk_map[cid], score) for cid, score in ranked], q_tokens


class MMRDenseRetriever(BaseRetriever):
    """
    Maximal Marginal Relevance (MMR) reranking over dense candidates to reduce
    redundant chunks from the same paragraph and boost multi-document recall.
    """

    name = "mmr"

    def __init__(
        self,
        embedder: BaseEmbedder,
        lambda_mult: float = 0.65,
        fetch_k_multiplier: int = 4,
    ) -> None:
        self.embedder = embedder
        self.lambda_mult = lambda_mult
        self.fetch_k_multiplier = fetch_k_multiplier
        self._chunks: list[Chunk] = []
        self._vectors: list[list[float]] = []

    def index(self, chunks: list[Chunk]) -> int:
        self._chunks = chunks
        texts = [c.text for c in chunks]
        self.embedder.fit(texts)
        self._vectors, tokens = self.embedder.embed_texts(texts)
        return tokens

    def retrieve(self, query: str, top_k: int) -> tuple[list[tuple[Chunk, float]], int]:
        q_vec, q_tokens = self.embedder.embed_query(query)
        rel_scores = [dot_product(q_vec, vec) for vec in self._vectors]
        fetch_k = min(len(self._chunks), max(top_k * self.fetch_k_multiplier, 15))
        candidates = sorted(range(len(self._chunks)), key=lambda i: rel_scores[i], reverse=True)[:fetch_k]

        selected: list[int] = []
        selected_scores: list[float] = []
        remaining = list(candidates)

        while remaining and len(selected) < top_k:
            best_idx = -1
            best_mmr = -1e9
            for idx in remaining:
                relevance = rel_scores[idx]
                diversity_penalty = 0.0
                if selected:
                    diversity_penalty = max(
                        dot_product(self._vectors[idx], self._vectors[s]) for s in selected
                    )
                mmr_score = self.lambda_mult * relevance - (1.0 - self.lambda_mult) * diversity_penalty
                if mmr_score > best_mmr:
                    best_mmr = mmr_score
                    best_idx = idx
            selected.append(best_idx)
            selected_scores.append(best_mmr)
            remaining.remove(best_idx)

        return [(self._chunks[i], sc) for i, sc in zip(selected, selected_scores)], q_tokens


def build_retriever(name: str, embedder: BaseEmbedder, params: dict[str, Any] | None = None) -> BaseRetriever:
    params = params or {}
    if name == "dense":
        return DenseRetriever(embedder=embedder)
    if name == "bm25":
        return BM25Retriever(k1=float(params.get("k1", 1.5)), b=float(params.get("b", 0.75)))
    if name == "hybrid_rrf":
        return HybridRRFRetriever(
            embedder=embedder,
            rrf_k=int(params.get("rrf_k", 60)),
            alpha=float(params.get("alpha", 0.55)),
        )
    if name == "mmr":
        return MMRDenseRetriever(
            embedder=embedder,
            lambda_mult=float(params.get("lambda_mult", 0.65)),
        )
    raise ValueError(f"Unknown retriever '{name}'. Choose from: dense, bm25, hybrid_rrf, mmr")
