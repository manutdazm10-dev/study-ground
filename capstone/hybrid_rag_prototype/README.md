# Hybrid RAG Prototype (FL-10 Capstone Starter)

Starter prototype inside `capstone/hybrid_rag_prototype/` exploring lexical + dense retrieval fusion and abstention for a retail/product assistant.

## Contents

- `hybrid_rag.py` — BM25 lexical scoring, optional OpenAI-compatible/OpenRouter embeddings (with a deterministic local hash-vector fallback when no API key is set), Reciprocal Rank Fusion (RRF), and a confidence/abstention check.
- `eval_hybrid.py` — Small smoke-test harness checking expected citations and abstention on out-of-scope queries.
- `data/sample_docs.jsonl` — Minimal sample catalog, return-policy, and POS guardrail fixtures.

## Quick Start

From the repository root:

```bash
python capstone/hybrid_rag_prototype/eval_hybrid.py
