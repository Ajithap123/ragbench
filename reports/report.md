# RAGBench Evaluation Report (`run_20261224_095425`)

- **Corpus:** `examples/corpus` (6 documents)
- **Queries:** `examples/eval_queries.json` (16 evaluation queries)
- **Configurations Evaluated:** 80

| Rank | Config | Chunker | Size | Retriever | Embedder | Recall@K | MRR | NDCG@K | KW Cov | p95 (ms) | $/1k Q | Pareto |
|---:|---|---|---:|---|---|---:|---:|---:|---:|---:|---:|:---:|
| 1 | `sentence_80t_hybrid_rrf_sim-openai-small_k4` | sentence | 80 | hybrid_rrf | sim-openai-small | 1.000 | 1.000 | 1.000 | 0.979 | 4.30 | $0.00028 |  |
| 2 | `fixed_80t_mmr_sim-openai-small_k4` | fixed | 80 | mmr | sim-openai-small | 1.000 | 1.000 | 1.000 | 0.771 | 7.95 | $0.00028 |  |
| 3 | `fixed_140t_hybrid_rrf_sim-openai-small_k4` | fixed | 140 | hybrid_rrf | sim-openai-small | 1.000 | 1.000 | 0.995 | 1.000 | 1.86 | $0.00028 |  |
| 4 | `fixed_140t_hybrid_rrf_sim-openai-large_k4` | fixed | 140 | hybrid_rrf | sim-openai-large | 1.000 | 1.000 | 0.995 | 1.000 | 2.81 | $0.00179 |  |
| 5 | `fixed_140t_bm25_none_k4` | fixed | 140 | bm25 | none (BM25) | 1.000 | 1.000 | 0.992 | 1.000 | 0.11 | $0.00000 | ★ |
| 6 | `fixed_80t_bm25_none_k4` | fixed | 80 | bm25 | none (BM25) | 1.000 | 1.000 | 0.992 | 0.979 | 0.17 | $0.00000 |  |
| 7 | `sentence_140t_hybrid_rrf_sim-openai-small_k4` | sentence | 140 | hybrid_rrf | sim-openai-small | 1.000 | 1.000 | 0.992 | 1.000 | 2.35 | $0.00028 |  |
| 8 | `recursive_140t_hybrid_rrf_sim-openai-small_k4` | recursive | 140 | hybrid_rrf | sim-openai-small | 1.000 | 1.000 | 0.992 | 1.000 | 2.66 | $0.00028 |  |
| 9 | `markdown_80t_hybrid_rrf_sim-openai-small_k4` | markdown | 80 | hybrid_rrf | sim-openai-small | 1.000 | 1.000 | 0.992 | 1.000 | 2.98 | $0.00028 |  |
| 10 | `fixed_140t_mmr_sim-openai-large_k4` | fixed | 140 | mmr | sim-openai-large | 1.000 | 1.000 | 0.992 | 0.896 | 11.85 | $0.00179 |  |
| 11 | `sentence_140t_bm25_none_k4` | sentence | 140 | bm25 | none (BM25) | 0.969 | 1.000 | 0.976 | 0.979 | 0.14 | $0.00000 |  |
| 12 | `markdown_80t_bm25_none_k4` | markdown | 80 | bm25 | none (BM25) | 0.969 | 1.000 | 0.976 | 0.979 | 0.15 | $0.00000 |  |
| 13 | `sentence_80t_bm25_none_k4` | sentence | 80 | bm25 | none (BM25) | 0.969 | 1.000 | 0.976 | 0.979 | 0.19 | $0.00000 |  |
| 14 | `recursive_140t_bm25_none_k4` | recursive | 140 | bm25 | none (BM25) | 0.969 | 1.000 | 0.976 | 0.979 | 0.19 | $0.00000 |  |
| 15 | `markdown_140t_bm25_none_k4` | markdown | 140 | bm25 | none (BM25) | 0.969 | 1.000 | 0.976 | 0.979 | 0.23 | $0.00000 |  |
| 16 | `recursive_80t_bm25_none_k4` | recursive | 80 | bm25 | none (BM25) | 0.969 | 1.000 | 0.976 | 0.948 | 0.27 | $0.00000 |  |
| 17 | `recursive_80t_hybrid_rrf_local-hash-256_k4` | recursive | 80 | hybrid_rrf | local-hash-256 | 0.969 | 1.000 | 0.976 | 0.948 | 1.99 | $0.00000 |  |
| 18 | `fixed_80t_dense_sim-openai-small_k4` | fixed | 80 | dense | sim-openai-small | 0.969 | 1.000 | 0.976 | 0.917 | 2.15 | $0.00028 |  |
| 19 | `fixed_140t_dense_sim-openai-large_k4` | fixed | 140 | dense | sim-openai-large | 0.969 | 1.000 | 0.976 | 0.979 | 2.18 | $0.00179 |  |
| 20 | `recursive_140t_hybrid_rrf_local-hash-256_k4` | recursive | 140 | hybrid_rrf | local-hash-256 | 0.969 | 1.000 | 0.976 | 0.979 | 2.49 | $0.00000 |  |
| 21 | `fixed_80t_hybrid_rrf_sim-openai-small_k4` | fixed | 80 | hybrid_rrf | sim-openai-small | 0.969 | 1.000 | 0.976 | 0.979 | 2.61 | $0.00028 |  |
| 22 | `sentence_80t_hybrid_rrf_local-hash-256_k4` | sentence | 80 | hybrid_rrf | local-hash-256 | 0.969 | 1.000 | 0.976 | 0.979 | 2.70 | $0.00000 |  |
| 23 | `markdown_140t_hybrid_rrf_sim-openai-small_k4` | markdown | 140 | hybrid_rrf | sim-openai-small | 0.969 | 1.000 | 0.976 | 0.979 | 3.00 | $0.00028 |  |
| 24 | `recursive_80t_hybrid_rrf_sim-openai-small_k4` | recursive | 80 | hybrid_rrf | sim-openai-small | 0.969 | 1.000 | 0.976 | 0.948 | 3.06 | $0.00028 |  |
| 25 | `sentence_140t_hybrid_rrf_sim-openai-large_k4` | sentence | 140 | hybrid_rrf | sim-openai-large | 0.969 | 1.000 | 0.976 | 0.979 | 3.85 | $0.00179 |  |
| 26 | `fixed_80t_dense_sim-openai-large_k4` | fixed | 80 | dense | sim-openai-large | 0.969 | 1.000 | 0.976 | 0.938 | 4.01 | $0.00179 |  |
| 27 | `sentence_140t_dense_sim-openai-large_k4` | sentence | 140 | dense | sim-openai-large | 0.969 | 1.000 | 0.976 | 0.979 | 4.18 | $0.00179 |  |
| 28 | `markdown_140t_hybrid_rrf_sim-openai-large_k4` | markdown | 140 | hybrid_rrf | sim-openai-large | 0.969 | 1.000 | 0.976 | 0.979 | 4.33 | $0.00179 |  |
| 29 | `recursive_140t_dense_sim-openai-large_k4` | recursive | 140 | dense | sim-openai-large | 0.969 | 1.000 | 0.976 | 0.979 | 4.59 | $0.00179 |  |
| 30 | `fixed_80t_hybrid_rrf_sim-openai-large_k4` | fixed | 80 | hybrid_rrf | sim-openai-large | 0.969 | 1.000 | 0.976 | 0.979 | 4.77 | $0.00179 |  |
| 31 | `recursive_140t_hybrid_rrf_sim-openai-large_k4` | recursive | 140 | hybrid_rrf | sim-openai-large | 0.969 | 1.000 | 0.976 | 0.979 | 5.01 | $0.00179 |  |
| 32 | `markdown_140t_dense_sim-openai-large_k4` | markdown | 140 | dense | sim-openai-large | 0.969 | 1.000 | 0.976 | 0.979 | 5.06 | $0.00179 |  |
| 33 | `markdown_80t_hybrid_rrf_sim-openai-large_k4` | markdown | 80 | hybrid_rrf | sim-openai-large | 0.969 | 1.000 | 0.976 | 0.979 | 5.25 | $0.00179 |  |
| 34 | `markdown_80t_dense_sim-openai-large_k4` | markdown | 80 | dense | sim-openai-large | 0.969 | 1.000 | 0.976 | 0.979 | 5.49 | $0.00179 |  |
| 35 | `sentence_80t_hybrid_rrf_sim-openai-large_k4` | sentence | 80 | hybrid_rrf | sim-openai-large | 0.969 | 1.000 | 0.976 | 0.958 | 5.62 | $0.00179 |  |
| 36 | `sentence_80t_dense_sim-openai-large_k4` | sentence | 80 | dense | sim-openai-large | 0.969 | 1.000 | 0.976 | 0.938 | 6.04 | $0.00179 |  |
| 37 | `recursive_80t_hybrid_rrf_sim-openai-large_k4` | recursive | 80 | hybrid_rrf | sim-openai-large | 0.969 | 1.000 | 0.976 | 0.948 | 6.37 | $0.00179 |  |
| 38 | `fixed_80t_mmr_sim-openai-large_k4` | fixed | 80 | mmr | sim-openai-large | 0.969 | 1.000 | 0.976 | 0.833 | 15.82 | $0.00179 |  |
| 39 | `sentence_140t_mmr_sim-openai-large_k4` | sentence | 140 | mmr | sim-openai-large | 0.969 | 1.000 | 0.976 | 0.906 | 16.25 | $0.00179 |  |
| 40 | `recursive_80t_mmr_sim-openai-large_k4` | recursive | 80 | mmr | sim-openai-large | 0.969 | 1.000 | 0.976 | 0.740 | 17.55 | $0.00179 |  |
| 41 | `recursive_140t_mmr_sim-openai-large_k4` | recursive | 140 | mmr | sim-openai-large | 0.969 | 1.000 | 0.976 | 0.896 | 18.09 | $0.00179 |  |
| 42 | `markdown_140t_mmr_sim-openai-large_k4` | markdown | 140 | mmr | sim-openai-large | 0.969 | 1.000 | 0.976 | 0.948 | 18.25 | $0.00179 |  |
| 43 | `markdown_80t_mmr_sim-openai-large_k4` | markdown | 80 | mmr | sim-openai-large | 0.969 | 1.000 | 0.976 | 0.927 | 18.82 | $0.00179 |  |
| 44 | `sentence_80t_mmr_sim-openai-large_k4` | sentence | 80 | mmr | sim-openai-large | 0.969 | 1.000 | 0.976 | 0.958 | 19.18 | $0.00179 |  |
| 45 | `recursive_80t_mmr_sim-openai-small_k4` | recursive | 80 | mmr | sim-openai-small | 1.000 | 0.969 | 0.972 | 0.875 | 9.51 | $0.00028 |  |
| 46 | `recursive_80t_dense_sim-openai-large_k4` | recursive | 80 | dense | sim-openai-large | 0.969 | 1.000 | 0.971 | 0.948 | 5.41 | $0.00179 |  |
| 47 | `markdown_140t_dense_sim-openai-small_k4` | markdown | 140 | dense | sim-openai-small | 0.969 | 0.969 | 0.962 | 0.979 | 2.34 | $0.00028 |  |
| 48 | `markdown_80t_dense_sim-openai-small_k4` | markdown | 80 | dense | sim-openai-small | 0.969 | 0.969 | 0.962 | 0.979 | 2.48 | $0.00028 |  |
| 49 | `markdown_140t_mmr_sim-openai-small_k4` | markdown | 140 | mmr | sim-openai-small | 0.969 | 0.969 | 0.962 | 0.958 | 8.27 | $0.00028 |  |
| 50 | `markdown_80t_mmr_sim-openai-small_k4` | markdown | 80 | mmr | sim-openai-small | 0.969 | 0.969 | 0.962 | 0.938 | 8.57 | $0.00028 |  |
| 51 | `sentence_140t_dense_sim-openai-small_k4` | sentence | 140 | dense | sim-openai-small | 0.969 | 0.969 | 0.953 | 0.979 | 1.73 | $0.00028 |  |
| 52 | `markdown_140t_hybrid_rrf_local-hash-256_k4` | markdown | 140 | hybrid_rrf | local-hash-256 | 0.969 | 0.969 | 0.953 | 0.948 | 1.74 | $0.00000 |  |
| 53 | `fixed_80t_hybrid_rrf_local-hash-256_k4` | fixed | 80 | hybrid_rrf | local-hash-256 | 0.969 | 0.969 | 0.953 | 0.979 | 2.24 | $0.00000 |  |
| 54 | `markdown_80t_hybrid_rrf_local-hash-256_k4` | markdown | 80 | hybrid_rrf | local-hash-256 | 0.969 | 0.969 | 0.953 | 0.948 | 2.50 | $0.00000 |  |
| 55 | `fixed_140t_hybrid_rrf_local-hash-256_k4` | fixed | 140 | hybrid_rrf | local-hash-256 | 0.969 | 0.969 | 0.953 | 0.979 | 2.94 | $0.00000 |  |
| 56 | `sentence_140t_mmr_sim-openai-small_k4` | sentence | 140 | mmr | sim-openai-small | 0.969 | 0.969 | 0.953 | 0.917 | 7.10 | $0.00028 |  |
| 57 | `sentence_80t_dense_sim-openai-small_k4` | sentence | 80 | dense | sim-openai-small | 1.000 | 0.938 | 0.949 | 0.958 | 3.66 | $0.00028 |  |
| 58 | `recursive_80t_dense_sim-openai-small_k4` | recursive | 80 | dense | sim-openai-small | 0.969 | 0.958 | 0.945 | 0.979 | 3.20 | $0.00028 |  |
| 59 | `recursive_140t_dense_sim-openai-small_k4` | recursive | 140 | dense | sim-openai-small | 0.969 | 0.938 | 0.930 | 0.958 | 2.30 | $0.00028 |  |
| 60 | `recursive_140t_mmr_sim-openai-small_k4` | recursive | 140 | mmr | sim-openai-small | 0.969 | 0.938 | 0.930 | 0.958 | 8.01 | $0.00028 |  |
| 61 | `sentence_80t_mmr_sim-openai-small_k4` | sentence | 80 | mmr | sim-openai-small | 0.969 | 0.938 | 0.930 | 0.938 | 9.66 | $0.00028 |  |
| 62 | `fixed_140t_dense_sim-openai-small_k4` | fixed | 140 | dense | sim-openai-small | 1.000 | 0.906 | 0.923 | 1.000 | 1.50 | $0.00028 |  |
| 63 | `fixed_140t_mmr_sim-openai-small_k4` | fixed | 140 | mmr | sim-openai-small | 1.000 | 0.906 | 0.923 | 0.833 | 4.88 | $0.00028 |  |
| 64 | `sentence_140t_hybrid_rrf_local-hash-256_k4` | sentence | 140 | hybrid_rrf | local-hash-256 | 0.969 | 0.927 | 0.921 | 0.979 | 1.51 | $0.00000 |  |
| 65 | `markdown_140t_dense_local-hash-256_k4` | markdown | 140 | dense | local-hash-256 | 0.906 | 0.906 | 0.885 | 0.885 | 1.76 | $0.00000 |  |
| 66 | `markdown_80t_dense_local-hash-256_k4` | markdown | 80 | dense | local-hash-256 | 0.906 | 0.906 | 0.885 | 0.885 | 1.85 | $0.00000 |  |
| 67 | `recursive_140t_mmr_local-hash-256_k4` | recursive | 140 | mmr | local-hash-256 | 0.969 | 0.875 | 0.882 | 0.896 | 5.75 | $0.00000 |  |
| 68 | `markdown_80t_mmr_local-hash-256_k4` | markdown | 80 | mmr | local-hash-256 | 0.906 | 0.896 | 0.877 | 0.896 | 5.46 | $0.00000 |  |
| 69 | `markdown_140t_mmr_local-hash-256_k4` | markdown | 140 | mmr | local-hash-256 | 0.906 | 0.896 | 0.877 | 0.917 | 6.06 | $0.00000 |  |
| 70 | `sentence_80t_mmr_local-hash-256_k4` | sentence | 80 | mmr | local-hash-256 | 0.969 | 0.828 | 0.852 | 0.719 | 9.16 | $0.00000 |  |
| 71 | `sentence_140t_dense_local-hash-256_k4` | sentence | 140 | dense | local-hash-256 | 0.906 | 0.854 | 0.851 | 0.865 | 1.42 | $0.00000 |  |
| 72 | `sentence_80t_dense_local-hash-256_k4` | sentence | 80 | dense | local-hash-256 | 0.969 | 0.818 | 0.849 | 0.802 | 1.95 | $0.00000 |  |
| 73 | `sentence_140t_mmr_local-hash-256_k4` | sentence | 140 | mmr | local-hash-256 | 0.906 | 0.849 | 0.847 | 0.885 | 4.83 | $0.00000 |  |
| 74 | `fixed_140t_mmr_local-hash-256_k4` | fixed | 140 | mmr | local-hash-256 | 0.969 | 0.802 | 0.840 | 0.854 | 3.80 | $0.00000 |  |
| 75 | `fixed_80t_dense_local-hash-256_k4` | fixed | 80 | dense | local-hash-256 | 0.969 | 0.802 | 0.836 | 0.833 | 1.39 | $0.00000 |  |
| 76 | `fixed_140t_dense_local-hash-256_k4` | fixed | 140 | dense | local-hash-256 | 0.969 | 0.797 | 0.836 | 0.896 | 1.13 | $0.00000 |  |
| 77 | `fixed_80t_mmr_local-hash-256_k4` | fixed | 80 | mmr | local-hash-256 | 0.969 | 0.792 | 0.832 | 0.667 | 5.75 | $0.00000 |  |
| 78 | `recursive_140t_dense_local-hash-256_k4` | recursive | 140 | dense | local-hash-256 | 0.844 | 0.828 | 0.815 | 0.802 | 1.55 | $0.00000 |  |
| 79 | `recursive_80t_mmr_local-hash-256_k4` | recursive | 80 | mmr | local-hash-256 | 0.906 | 0.802 | 0.813 | 0.635 | 6.60 | $0.00000 |  |
| 80 | `recursive_80t_dense_local-hash-256_k4` | recursive | 80 | dense | local-hash-256 | 0.844 | 0.766 | 0.764 | 0.698 | 2.27 | $0.00000 |  |
