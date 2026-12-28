# Hybrid RAG Retail Product Assistant — Prototype & Architecture Spec

- **Status:** Design Spec + Local Starter Prototype (`hybrid_rag_prototype/`; no live hosted deployment or external benchmark report yet)
- **Context:** SmartPOS AI / FYP retail assistant design referenced alongside FL-10 AI Fluency track deliverables

## Objective & Target Users
Build and validate a retrieval-grounded retail product assistant that answers catalog, pricing, and inventory questions in English and Roman Urdu using verified store records rather than unverified model memory. Intended for store staff, operators, and reviewers evaluating hybrid retrieval, abstention, and data safety.

## Prototype Architecture
```text
User Query (EN / Roman Urdu)
        │
        ▼
PII & Input Sanitization Layer
        │
        ├──▶ Catalog / Policy Chunks ──▶ BM25 + Vector Retrieval (RRF Fusion)
        └──▶ Operational Metrics     ──▶ Read-Only SQL Aggregation
        │
        ▼
Context Assembly & Grounding Check
        ├─ Low confidence / unverified context ──▶ Abstain / Safe Fallback
        └─ Grounded context present          ──▶ Response Generation
