# Production Retrieval-Augmented Generation (RAG) Engineering

## Chunking Trade-offs
Chunk size directly controls the precision-recall trade-off in RAG pipelines. Small chunks (100–200 tokens) maximize embedding specificity for factual lookups, but risk severing cross-sentence context and inflating vector index size. Large chunks (512–1024 tokens) preserve broader narrative context but dilute vector representations and consume LLM prompt budget.

## Hybrid Retrieval and Reciprocal Rank Fusion
Dense vector embeddings excel at semantic paraphrasing and conceptual matching, yet frequently miss exact error codes, SKUs, acronyms, or rare proper nouns. Okapi BM25 lexical search handles exact term matching cleanly. Combining both ranked lists using Reciprocal Rank Fusion (RRF) with constant k=60 consistently outperforms either retriever alone without requiring score normalization.

## Diversity with MMR and Reranking
Top-K dense search often returns four near-duplicate overlapping chunks from the same paragraph, starving multi-hop prompts of complementary evidence. Maximal Marginal Relevance (MMR) balances query similarity against inter-chunk redundancy using a lambda parameter. In latency-tolerant pipelines, a cross-encoder reranker further lifts NDCG@5 over bi-encoder recall candidates.

## Evaluation Driven Development
Evaluating retrieval independently from generation isolates failure modes. Core offline retrieval metrics include Recall@K (did the right document enter context?), MRR (how high was the first relevant hit?), and NDCG@K (are relevant documents ranked near the top?). Tracking p95 retrieval latency alongside embedding cost per 1,000 queries reveals the true Pareto frontier.
