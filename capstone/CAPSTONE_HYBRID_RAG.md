# Hybrid RAG Retail Product Assistant — Scoped Capstone Note

- **Status:** Scoped / Documentation Only (no live hosted deployment, public code repo, or attached external benchmark report yet)
- **Context:** SmartPOS AI / FYP retail assistant design referenced alongside FL-10 AI Fluency track deliverables

## Objective & Target Users
Design a retail product assistant that answers catalog, pricing, and inventory questions in English and Roman Urdu using grounded store records rather than unverified model memory. Intended for store staff, operators, and reviewers evaluating retrieval boundaries and data safety.

## Planned Architecture
```text
User Query (EN / Roman Urdu)
        │
        ▼
PII & Input Sanitization Layer
        │
        ├──▶ Catalog / Policy Chunks ──▶ Vector Retrieval
        └──▶ Operational Metrics     ──▶ Read-Only SQL Aggregation
        │
        ▼
Context Assembly & Grounding Check
        ├─ Insufficient / unverified context ──▶ Abstain / Safe Fallback
        └─ Grounded context present          ──▶ Response Generation
        ## Prototype Status (FL-10)

- **Current state:** Architecture specification paired with a minimal local prototype in `hybrid_rag_prototype/`.
- **Included files:** `hybrid_rag.py` (BM25 + RRF + abstention check, optional OpenRouter/OpenAI embeddings with deterministic hash fallback), `eval_hybrid.py`, and `data/sample_docs.jsonl`.
- **Not yet done:** Production deployment, external retrieval benchmarks on real catalogs, live read-only SQL/POS wiring, and adversarial PII/prompt-injection testing.
