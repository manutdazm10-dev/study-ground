# Letter to My Week-1 Self

Hey Week-1 Azm,

When you started this AI Fluency track, you probably imagined finishing with a flashy, feature-packed AI app that answered every question effortlessly and looked impressive on a single screenshot. You were already balancing Computer Science coursework at the University of Education, your Final Year Project work, and notebooks like `w01_research_question.ipynb`, `w02_ml_task_framing.ipynb`, and `w04_signal_audit.ipynb`, so it was easy to assume the main bottleneck would be model cleverness or prompt tricks.

Here is what actually changed: the real work turned out to be boundaries, verification, and restraint. Building StudyGround v2 in `manutdazm10-dev/study-ground` taught me that a simpler, inspectable pipeline beats an opaque one when you need to defend every answer. Instead of relying on heavy external dependencies or hoping a model guesses right, I leaned into a zero-dependency TF-IDF CLI, source-grounded retrieval, and an explicit abstention threshold (`0.18`) so the system refuses to fabricate when evidence is missing. I also had to be honest about scope on the capstone side: the Hybrid RAG retail assistant design (`capstone/CAPSTONE_HYBRID_RAG.md`) is real in architecture and requirements, but it is still scoped/documentation-only rather than a live deployment with external benchmarks attached.

Three lessons from this track are the ones I would carry into any engineering team or research project:

1. **Grounding and abstention come before polish.** A system that says "I don't know" below a clear threshold is far more trustworthy in study workflows, POS operations, or customer support than one that hallucinates fluently.
2. **Reproducible checks beat vibe-testing.** Manual spot checks are fine for a first smoke test, but locking fixtures and running `eval_v2.py` (`5/5`, `1.00`) is what turns "it seemed to work in Codespaces" into something another person can audit.
3. **Explicit human verification and AI transparency protect credibility.** Using AI to draft docs, structure indexes, or brainstorm speeds up iteration, but checking CLI outputs, `README.md` claims, links, and honest limitations yourself is non-negotiable.

If I were starting again from v2, here is what I would build next:

- **Tighter module integration:** Wire the standalone `tracker.py` and `scheduler.py` utilities cleanly into `agent.py` with end-to-end tests instead of leaving them loosely coupled.
- **Harder evaluation coverage:** Expand `eval_queries.json` beyond happy-path and basic abstention prompts to include near-duplicate distractors, multi-hop notes, and regression cases.
- **Safer capstone validation:** Take the scoped Hybrid RAG design through read-only SQL permission checks, PII sanitization tests, and a small, reproducible retrieval benchmark before calling anything production-ready.

Keep the scope honest, verify what you claim, and ship the index.

— Azm (FL-10)
