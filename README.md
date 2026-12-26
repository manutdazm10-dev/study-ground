# StudyGround — Source-Grounded CS & ML Study Coach Agent

A lightweight, zero-dependency Python study coach agent (`indexer.py` and `agent.py`) that indexes local Markdown study notes into `index.json` and answers questions using TF-IDF cosine similarity with a similarity guardrail that abstains when evidence is missing.

- **Repository:** https://github.com/manutdazm10-dev/studyground

---

## What It Does & Who It's For

- **What it does:** Chunks local Markdown files under `notes/` on `##` headings with source file and heading metadata (`indexer.py`), builds a local JSON index (`index.json`), and runs an interactive CLI assistant (`agent.py`) that retrieves matching chunks or abstains when the top cosine similarity falls below `MIN_SCORE_THRESHOLD` (`0.18`).
- **Who it's for:** CS and ML students or reviewers who want an auditable, offline-capable study retrieval CLI without API keys, rate limits, or ungrounded guesses.

*(Scope note: Retrieval-only CLI over local Markdown notes. It does not call external LLMs, browse the web, or verify whether your raw notes contain factual errors.)*

---

## Project Structure

```text
studyground/
├── notes/
│   ├── ml_basics.md
│   └── dbms_notes.md
├── indexer.py
├── agent.py
├── requirements.txt
└── README.md
```

---

## Architecture Sketch

```text
notes/*.md (Markdown study notes)
        │
        ▼
indexer.py  ──▶  index.json (chunks, source filename, heading, tokens)
                      │
                      ▼
User CLI Query  ──▶  agent.py
                      ├─ compute_idf() + cosine similarity scoring
                      ├─ score < 0.18  ──▶  [ABSTAINED] guardrail message
                      └─ score >= 0.18 ──▶  cited heading + chunk text
```

---

## Setup (From Scratch)

Uses the Python standard library only (`requirements.txt` has no external packages to install).

```bash
# 1. Clone the repository
git clone [https://github.com/manutdazm10-dev/studyground.git](https://github.com/manutdazm10-dev/studyground.git)
cd studyground

# 2. Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate        # macOS / Linux
# .venv\Scripts\activate         # Windows PowerShell

# 3. Verify requirements.txt (no third-party packages required)
pip install -r requirements.txt
```

---

## Usage Examples

### 1. Build the index
```bash
python indexer.py
```

### 2. Run the study coach CLI
```bash
python agent.py
```

Sample interactive session:

- **In-scope question:** `What is the difference between supervised and unsupervised learning?` → Returns the `Supervised vs Unsupervised Learning` section from `ml_basics.md`.
- **In-scope question:** `What are the ACID properties in DBMS?` → Returns the `ACID Properties` section from `dbms_notes.md`.
- **Out-of-scope guardrail check:** `What is the price of Bitcoin today?` → Triggers `[ABSTAINED | top similarity=... < 0.18]` instead of answering from outside memory.

---

## Evaluation Results (Current Status)

Formal multi-query v2 benchmark metrics have not been recorded yet. Current verification reflects the smoke-test plan across `notes/ml_basics.md` and `notes/dbms_notes.md`:

| Check Type | Prompts Tested | Expected Behavior | Status |
| --- | ---: | --- | --- |
| Index build (`indexer.py`) | 2 Markdown files (6 chunks) | Writes `index.json` with source/heading metadata | Smoke-tested |
| Grounded Q&A (`agent.py`) | 2 in-scope CS/ML prompts | Returns matching section above `0.18` threshold | Smoke-tested |
| Abstention guardrail | 1 out-of-scope prompt | Emits `[ABSTAINED]` below `0.18` threshold | Smoke-tested |

---

## Limitations

1. **No formal v2 eval yet:** Accuracy, recall, and threshold sensitivity (`MIN_SCORE_THRESHOLD = 0.18`) have not yet been benchmarked across a larger labeled question set.
2. **Lexical TF-IDF only:** `agent.py` matches exact alphanumeric tokens (`re.findall(r"[a-z0-9]+", ...)`), so synonyms, paraphrases, or typos can lower similarity below `0.18`.
3. **Single top chunk returned:** `answer_question()
