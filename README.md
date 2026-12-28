# StudyGround — Source-Grounded CS & ML Study Coach CLI

A lightweight, zero-dependency Python study coach agent (`indexer.py` and `agent.py`) that indexes local Markdown study notes into `index.json` and answers questions using TF-IDF cosine similarity with a grounding guardrail that abstains when evidence is missing.

- **Repository:** https://github.com/manutdazm10-dev/study-ground

---

## What It Does & Who It's For

- **What it does:** Chunks local Markdown files under `notes/` on `##` headings with source file and heading metadata (`indexer.py`), builds a local JSON index (`index.json`), and runs an interactive CLI assistant (`agent.py`) that retrieves matching chunks or abstains when the top cosine similarity falls below `MIN_SCORE_THRESHOLD` (`0.18`).
- **Who it's for:** CS and ML students or reviewers who want an auditable, offline-capable study retrieval CLI without API keys, rate limits, or ungrounded guesses.

*(Scope note: Retrieval-only CLI over local Markdown notes. It does not call external LLMs, browse the web, or verify whether your raw notes contain factual errors.)*

---

## Project Structure

```text
study-ground/
├── notes/
│   ├── ml_basics.md
│   └── dbms_notes.md
├── indexer.py          # Chunks Markdown notes and builds index.json
├── index.json          # Local token and metadata index
├── agent.py            # Interactive CLI Q&A loop with 0.18 abstention guardrail
├── eval_queries.json   # Benchmark fixture set (in-scope and out-of-scope queries)
├── eval_v2.py          # Automated TF-IDF evaluation runner
├── eval_report.json    # Latest benchmark snapshot (5/5 passed)
├── tracker.py          # Atomic JSON event logger (writes study_log.json)
├── scheduler.py        # SuperMemo SM-2 spaced-repetition helper
├── requirements.txt    # Standard library only (zero external packages)
└── README.md
```

---

## Architecture Sketch

```text
notes/*.md (Markdown study notes)
        │
        ▼
indexer.py  ──(splits on ## headings + tokenizes)──►  index.json
                                                          │
                         ┌────────────────────────────────┴───────────────────────────────┐
                         ▼                                                                ▼
                    agent.py                                                         eval_v2.py
         (CLI Q&A loop + TF-IDF cosine                                   (runs eval_queries.json fixtures
          similarity + 0.18 abstention)                                    ──► writes eval_report.json)

   [v2 standalone helper modules]
   • tracker.py   ──► study_log.json (atomic JSON event logging)
   • scheduler.py ──► SuperMemo SM-2 spaced-repetition state & due dates
```

---

## Setup (From Scratch)

Requires **Python 3.10+**. Uses the Python standard library only (`requirements.txt` has no external packages to install).

```bash
# 1. Clone the repository
git clone https://github.com/manutdazm10-dev/study-ground.git
cd study-ground

# 2. (Optional) Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate        # macOS / Linux
# .venv\Scripts\activate         # Windows PowerShell

# 3. Build the local search index from notes/*.md
python indexer.py

# 4. Run the interactive study coach CLI
python agent.py

# 5. Run the automated v2 evaluation benchmark
python eval_v2.py
```

---

## Usage Examples

### 1. Grounded retrieval (in-scope query)
```text
You: supervised vs unsupervised learning

[ml_basics.md — Supervised vs Unsupervised Learning | similarity=0.54]
## Supervised vs Unsupervised Learning
Supervised learning trains on labeled input-output pairs (e.g., predicting house prices or spam detection). Unsupervised learning finds hidden structure in unlabeled data (e.g., K-Means clustering or PCA).
```

### 2. Grounded retrieval (DBMS query)
```text
You: normalization 1NF 2NF 3NF

[dbms_notes.md — Normalization | similarity=0.51]
## Normalization
Normalization reduces redundancy and update anomalies. 1NF requires atomic values; 2NF removes partial dependencies; 3NF removes transitive dependencies.
```

### 3. Abstention guardrail (out-of-scope query)
```text
You: binary search tree complexity

[ABSTAINED | top similarity=0.00 < 0.18]
I couldn't find enough evidence in your indexed notes to answer that reliably. Add a note covering this topic and re-run `python indexer.py`.
```

Type `exit` (or `quit`) to close the CLI cleanly.

---

## v2 Evaluation Results

Benchmark executed live in GitHub Codespaces against `notes/ml_basics.md` and `notes/dbms_notes.md` using `eval_queries.json` at `MIN_SCORE_THRESHOLD = 0.18`:

| Test ID | Query | Expected | Score | Abstained | Matched Source | Status |
| :--- | :--- | :--- | :---: | :---: | :--- | :---: |
| `ml_01` | `supervised vs unsupervised learning` | Grounded (`ml_basics.md`) | `0.54` | `False` | `ml_basics.md` | **PASS** |
| `dbms_01` | `normalization 1NF 2NF 3NF` | Grounded (`dbms_notes.md`) | `0.51` | `False` | `dbms_notes.md` | **PASS** |
| `dbms_02` | `ACID properties atomicity consistency` | Grounded (`dbms_notes.md`) | `0.40` | `False` | `dbms_notes.md` | **PASS** |
| `oob_01` | `binary search tree complexity` | Abstain | `0.00` | `True` | `None` | **PASS** |
| `oob_02` | `how are you?` | Abstain | `0.00` | `True` | `None` | **PASS** |

- **Overall:** `5/5 passed (pass rate = 1.00)`
- **Source hit rate:** `1.00` (`3/3` in-scope queries matched the expected source file and heading)
- **Abstention accuracy:** `1.00` (`2/2` out-of-scope queries properly abstained)

---

## Limitations

1. **Lexical TF-IDF only (no semantic understanding):** `agent.py` matches exact alphanumeric tokens (`re.findall(r"[a-z0-9]+", ...)`), so synonyms, paraphrases, or typos can lower similarity below `0.18` and trigger false abstentions.
2. **Small evaluation fixture:** `eval_queries.json` currently contains 5 queries across 2 Markdown files. It verifies core retrieval and abstention, not edge-case phrasing or larger note collections.
3. **Single top chunk returned:** `answer_question()` returns only the highest-scoring section rather than synthesizing across multiple related notes.
4. **v2 helper modules are standalone:** `tracker.py` (`study_log.json`) and `scheduler.py` (SuperMemo SM-2) are implemented as standalone modules and are not yet wired into interactive flags inside `agent.py`.
5. **Fixed threshold:** `MIN_SCORE_THRESHOLD = 0.18` is tuned for short CS/ML notes and may need recalibration as `notes/` grows.

---

## AI Transparency Note

I built StudyGround with AI assistance (Gemini for debugging syntax and indentation in `agent.py`, drafting `eval_v2.py`, `eval_queries.json`, `tracker.py`, and `scheduler.py`, and structuring this README). What I verified myself: I ran `python indexer.py`, `python agent.py`, and `python eval_v2.py` live in GitHub Codespaces against my own `notes/` folder, manually checked both grounded retrieval outputs and `[ABSTAINED]` guardrails, confirmed the `5/5` benchmark results, recorded the live demo, and pushed the repository to `main`.