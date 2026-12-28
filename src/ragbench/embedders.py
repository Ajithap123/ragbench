"""Embedding adapters with built-in token accounting and USD cost modeling."""

from __future__ import annotations

import hashlib
import math
import os
import re
from abc import ABC, abstractmethod
from collections import Counter

from ragbench.chunkers import estimate_tokens


def tokenize_normalized(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


class BaseEmbedder(ABC):
    name: str = "base"
    dimension: int = 256
    cost_per_1m_tokens_usd: float = 0.0

    def fit(self, corpus_texts: list[str]) -> None:
        """Optional corpus fitting hook for statistical local embedders (e.g., IDF weights)."""

    @abstractmethod
    def embed_texts(self, texts: list[str]) -> tuple[list[list[float]], int]:
        """Return (unit-normalized dense vectors, total_tokens_billed)."""
        raise NotImplementedError

    def embed_query(self, query: str) -> tuple[list[float], int]:
        vecs, tokens = self.embed_texts([query])
        return vecs[0], tokens

    def estimate_cost(self, token_count: int) -> float:
        return (token_count / 1_000_000.0) * self.cost_per_1m_tokens_usd


class LocalHashedTfIdfEmbedder(BaseEmbedder):
    """
    Zero-dependency, deterministic dense embedder using signed feature hashing over
    unigrams, bigrams, and character trigrams weighted by corpus IDF.
    Runs completely offline for fast local benchmarks & CI regression tests.
    """

    def __init__(
        self,
        name: str = "local-hash-256",
        dimension: int = 256,
        use_char_ngrams: bool = True,
        cost_per_1m_tokens_usd: float = 0.0,
    ) -> None:
        self.name = name
        self.dimension = dimension
        self.use_char_ngrams = use_char_ngrams
        self.cost_per_1m_tokens_usd = cost_per_1m_tokens_usd
        self._idf: dict[str, float] = {}
        self._default_idf: float = 1.0

    def _extract_features(self, text: str) -> list[str]:
        tokens = tokenize_normalized(text)
        feats: list[str] = list(tokens)
        # Word bigrams capture phrase semantics (e.g. "barren plateau", "circuit breaker")
        for i in range(len(tokens) - 1):
            feats.append(f"{tokens[i]}_{tokens[i + 1]}")
        # Character 4-grams capture morphological similarity (e.g. index / indexing / indexed)
        if self.use_char_ngrams:
            for tok in tokens:
                if len(tok) >= 4:
                    padded = f"<{tok}>"
                    for i in range(len(padded) - 3):
                        feats.append(f"c:{padded[i : i + 4]}")
        return feats

    def fit(self, corpus_texts: list[str]) -> None:
        doc_freq: Counter[str] = Counter()
        n_docs = max(1, len(corpus_texts))
        for txt in corpus_texts:
            for feat in set(self._extract_features(txt)):
                doc_freq[feat] += 1
        self._idf = {
            feat: math.log((1.0 + n_docs) / (1.0 + df)) + 1.0
            for feat, df in doc_freq.items()
        }
        self._default_idf = math.log((1.0 + n_docs) / 1.0) + 1.0

    def _hash_feature(self, feature: str) -> tuple[int, float]:
        digest = hashlib.blake2b(feature.encode("utf-8"), digest_size=8).digest()
        val = int.from_bytes(digest, "little")
        bucket = val % self.dimension
        sign = 1.0 if ((val >> 63) & 1) == 0 else -1.0
        return bucket, sign

    def embed_texts(self, texts: list[str]) -> tuple[list[list[float]], int]:
        vectors: list[list[float]] = []
        total_tokens = 0
        for text in texts:
            total_tokens += estimate_tokens(text)
            vec = [0.0] * self.dimension
            counts = Counter(self._extract_features(text))
            for feat, tf in counts.items():
                weight = (1.0 + math.log(tf)) * self._idf.get(feat, self._default_idf)
                if feat.startswith("c:"):
                    weight *= 0.35
                elif "_" in feat:
                    weight *= 1.25
                bucket, sign = self._hash_feature(feat)
                vec[bucket] += sign * weight
            norm = math.sqrt(sum(v * v for v in vec))
            if norm > 0.0:
                vec = [v / norm for v in vec]
            vectors.append(vec)
        return vectors, total_tokens


class OpenAIEmbedder(BaseEmbedder):
    """Adapter for OpenAI Embeddings API (requires `openai` extra and OPENAI_API_KEY)."""

    PRICING = {
        "text-embedding-3-small": (1536, 0.02),
        "text-embedding-3-large": (3072, 0.13),
    }

    def __init__(self, model: str = "text-embedding-3-small") -> None:
        self.model = model
        self.name = f"openai:{model}"
        dim, price = self.PRICING.get(model, (1536, 0.02))
        self.dimension = dim
        self.cost_per_1m_tokens_usd = price
        self._client = None

    def _get_client(self):
        if self._client is None:
            try:
                from openai import OpenAI
            except ImportError as exc:
                raise RuntimeError(
                    "Install OpenAI support via `pip install -e '.[openai]'`"
                ) from exc
            if not os.getenv("OPENAI_API_KEY"):
                raise RuntimeError("OPENAI_API_KEY environment variable is not set.")
            self._client = OpenAI()
        return self._client

    def embed_texts(self, texts: list[str]) -> tuple[list[list[float]], int]:
        client = self._get_client()
        resp = client.embeddings.create(model=self.model, input=texts)
        vectors = [item.embedding for item in resp.data]
        tokens = getattr(resp.usage, "total_tokens", sum(estimate_tokens(t) for t in texts))
        return vectors, tokens


class SentenceTransformerEmbedder(BaseEmbedder):
    """Local HuggingFace SentenceTransformer adapter (zero API cost)."""

    def __init__(self, model_name: str = "all-MiniLM-L6-v2") -> None:
        self.model_name = model_name
        self.name = f"st:{model_name}"
        self.cost_per_1m_tokens_usd = 0.0
        self._model = None

    def _get_model(self):
        if self._model is None:
            try:
                from sentence_transformers import SentenceTransformer
            except ImportError as exc:
                raise RuntimeError(
                    "Install local transformer support via `pip install -e '.[st]'`"
                ) from exc
            self._model = SentenceTransformer(self.model_name)
            self.dimension = self._model.get_sentence_embedding_dimension()
        return self._model

    def embed_texts(self, texts: list[str]) -> tuple[list[list[float]], int]:
        model = self._get_model()
        vecs = model.encode(texts, normalize_embeddings=True).tolist()
        tokens = sum(estimate_tokens(t) for t in texts)
        return vecs, tokens


def build_embedder(spec: str) -> BaseEmbedder:
    """
    Resolve embedder from a string spec:
      - local-hash-128 / local-hash-256 / local-hash-512
      - local-word-256 (no char n-grams)
      - sim-openai-small / sim-openai-large (offline pricing simulation for cost benchmarking)
      - openai:text-embedding-3-small / openai:text-embedding-3-large
      - st:all-MiniLM-L6-v2
    """
    if spec.startswith("local-hash-"):
        dim = int(spec.split("-")[-1])
        return LocalHashedTfIdfEmbedder(name=spec, dimension=dim, use_char_ngrams=True)
    if spec.startswith("local-word-"):
        dim = int(spec.split("-")[-1])
        return LocalHashedTfIdfEmbedder(name=spec, dimension=dim, use_char_ngrams=False)
    if spec == "sim-openai-small":
        return LocalHashedTfIdfEmbedder(
            name=spec, dimension=384, use_char_ngrams=True, cost_per_1m_tokens_usd=0.02
        )
    if spec == "sim-openai-large":
        return LocalHashedTfIdfEmbedder(
            name=spec, dimension=768, use_char_ngrams=True, cost_per_1m_tokens_usd=0.13
        )
    if spec.startswith("openai:"):
        return OpenAIEmbedder(model=spec.split(":", 1)[1])
    if spec.startswith("st:"):
        return SentenceTransformerEmbedder(model_name=spec.split(":", 1)[1])
    raise ValueError(f"Unknown embedder spec: '{spec}'")
