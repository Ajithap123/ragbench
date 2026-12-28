# RAGBench — Automated RAG Evaluation & Chunking Harness

> **Stop guessing chunk sizes.** RAGBench systematically benchmarks document chunkers, embedding models, and retrieval strategies over your corpus—reporting **Recall@K, MRR, NDCG@K, Keyword Coverage, p50/p95 Latency, Cost per 1,000 Queries, and the Pareto Frontier** via CLI and an interactive Tailwind web dashboard.

![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Zero-Config](https://img.shields.io/badge/offline%20mode-zero%20API%20keys-brightgreen)

---

## Architecture

```mermaid
flowchart LR
    A[Corpus .md/.txt] --> B[Chunker Matrix<br/>Fixed / Recursive / Sentence / Markdown]
    B --> C[Embedder Adapters<br/>Local Hash TF-IDF / OpenAI / SentenceTransformers]
    C --> D[Retriever Engine<br/>Dense / Okapi BM25 / Hybrid RRF / MMR]
    E[Eval Queries JSON] --> D
    D --> F[Metrics & Cost Engine<br/>Recall@K, MRR, NDCG@K, p95 ms, $/1k Q, Pareto]
    F --> G[Exporters<br/>JSON / CSV / Markdown / Standalone HTML]
    F --> H[Interactive Tailwind Dashboard<br/>ragbench serve]
```

## Key Features

- **4 Chunking Strategies:** Fixed sliding window (`fixed`), hierarchical recursive (`recursive`), sentence-boundary (`sentence`), and header-aware Markdown (`markdown`).
- **4 Retrieval Algorithms:** Dense Cosine (`dense`), Okapi BM25 (`bm25`), Reciprocal Rank Fusion (`hybrid_rrf`), and Maximal Marginal Relevance (`mmr`).
- **Zero-Key Offline Mode + Production Adapters:** Runs completely offline out of the box using deterministic signed-hash TF-IDF + n-gram vectors (plus cost-modeled `sim-openai-small` / `sim-openai-large`), with drop-in adapters for `openai:text-embedding-3-*` and `st:all-MiniLM-L6-v2`.
- **CI Regression Gating:** Pass `--min-recall 0.80` in GitHub Actions to fail pull requests that degrade retrieval accuracy.
- **Interactive Web Dashboard (Tailwind CSS + Chart.js):** Filter by chunker/retriever/embedder, inspect the Recall vs. p95 Latency Pareto scatter plot, drill down into individual query misses, and export CSV/JSON reports in one click.

---

## Quickstart (30 Seconds, Zero API Keys)

```bash
# 1. Clone and install in editable mode
git clone https://github.com/<your-username>/ragbench.git
cd ragbench
pip install -e ".[dev]"

# 2. Run the full benchmark matrix on the included engineering corpus
ragbench run --config examples/benchmark_config.json --out-dir reports

# 3. Launch the interactive Tailwind web dashboard
ragbench serve --report reports/latest_report.json --port 8080
```

Or open the standalone exported HTML report directly in any browser without running a server:

```bash
open reports/report.html   # macOS
xdg-open reports/report.html  # Linux
```

---

## CLI Reference

| Command | Description |
|---|---|
| `ragbench run --config <path> --out-dir reports` | Executes the full cartesian matrix and writes `latest_report.json`, `summary.csv`, `report.md`, and `report.html`. |
| `ragbench run --config <path> --min-recall 0.80` | Fails with exit code `1` if the top configuration's Recall@K drops below `0.80` (ideal for CI/CD). |
| `ragbench serve --report reports/latest_report.json --port 8080` | Serves the interactive Tailwind + Chart.js dashboard locally. |

---

## Engineering Trade-offs

- **Zero-dependency core vs. heavy ML frameworks:** Keeping the core engine in pure Python stdlib guarantees `<5s` CI runs, zero dependency conflicts, and instant onboarding for anyone cloning the repo. External providers (`openai`, `sentence-transformers`) are isolated behind clean `BaseEmbedder` optional extras.
- **Retrieval-first evaluation vs. LLM-as-a-Judge:** Evaluating retrieval independently (Recall@K, MRR, NDCG@K, Keyword Coverage) isolates chunking and indexing regressions cleanly without paying LLM judge latency/cost on every grid sweep.
- **Deduplicated NDCG@K:** When multiple retrieved chunks originate from the same relevant document, naive NDCG double-counts gains; RAGBench deduplicates per-document relevance gains so chunk spam doesn't game ranking metrics.
- **Self-contained HTML + live server reuse:** Both `report.html` and `ragbench serve` share a single Tailwind + Chart.js renderer, meaning exported reports can be attached directly to PRs or Slack threads without hosting infrastructure.

---

## Running Tests

```bash
pytest -v
```

## Project Layout

```text
ragbench/
├── .github/workflows/ci.yml      # Automated test + benchmark regression gate
├── examples/
│   ├── corpus/                   # 6 technical engineering Markdown docs
│   ├── eval_queries.json         # 16 exact, conceptual, and multi-hop queries
│   └── benchmark_config.json     # Experiment grid specification
├── src/ragbench/
│   ├── chunkers.py               # Fixed, Recursive, Sentence, Markdown chunkers
│   ├── embedders.py              # Offline TF-IDF hash, OpenAI, SentenceTransformers
│   ├── retrievers.py             # Dense, Okapi BM25, Hybrid RRF, MMR
│   ├── metrics.py                # Recall@K, MRR, NDCG@K, percentiles, Pareto
│   ├── runner.py                 # Grid expansion & benchmark execution engine
│   ├── exporter.py               # JSON, CSV, Markdown, Tailwind HTML exporters
│   ├── dashboard.py              # Lightweight HTTP dashboard server
│   └── cli.py                    # `ragbench` CLI entrypoint
├── tests/                        # Unit & end-to-end integration tests
├── Dockerfile
└── pyproject.toml
```
