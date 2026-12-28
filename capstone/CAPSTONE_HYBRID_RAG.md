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
