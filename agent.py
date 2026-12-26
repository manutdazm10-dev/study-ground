import json
import math
import re
from collections import Counter
from pathlib import Path

INDEX_FILE = Path("index.json")
MIN_SCORE_THRESHOLD = 0.18  # Grounding guardrail: reject weak matches


def tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


def load_index() -> list[dict]:
    if not INDEX_FILE.exists():
        raise FileNotFoundError("index.json not found. Run `python indexer.py` first.")
    return json.loads(INDEX_FILE.read_text(encoding="utf-8"))


def compute_idf(chunks: list[dict]) -> dict[str, float]:
    n_docs = len(chunks)
    df: Counter[str] = Counter()
    for chunk in chunks:
        for token in set(chunk["tokens"]):
            df[token] += 1
    return {t: math.log((n_docs + 1) / (count + 1)) + 1.0 for t, count in df.items()}


def score_chunk(query_tokens: list[str], chunk_tokens: list[str], idf: dict[str, float]) -> float:
    if not query_tokens or not chunk_tokens:
        return 0.0
    q_counts = Counter(query_tokens)
    c_counts = Counter(chunk_tokens)
    common = set(q_counts) & set(c_counts)
    dot = sum(q_counts[t] * c_counts[t] * (idf.get(t, 1.0) ** 2) for t in common)
    q_norm = math.sqrt(sum((q_counts[t] * idf.get(t, 1.0)) ** 2 for t in q_counts))
    c_norm = math.sqrt(sum((c_counts[t] * idf.get(t, 1.0)) ** 2 for t in c_counts))
    return dot / (q_norm * c_norm) if q_norm and c_norm else 0.0


def answer_question(query: str, chunks: list[dict], idf: dict[str, float]) -> str:
    q_tokens = tokenize(query)
    scored = sorted(
        ((score_chunk(q_tokens, c["tokens"], idf), c) for c in chunks),
        key=lambda x: x[0],
        reverse=True,
    )
    best_score, best_chunk = scored[0]

    # Guardrail: abstain if query isn't grounded in the indexed notes
    if best_score < MIN_SCORE_THRESHOLD:
        return (
            f"[ABSTAINED | top similarity={best_score:.2f} < {MIN_SCORE_THRESHOLD}]\n"
            "I couldn't find enough evidence in your indexed notes to answer that reliably. "
            "Add a note covering this topic and re-run `python indexer.py`."
        )

   return (
        f"[{best_chunk['source']} — {best_chunk['heading']} | similarity={best_score:.2f}]\n\n"
        f"{best_chunk['text']}"
    )


def main() -> None:
    chunks = load_index()
    idf = compute_idf(chunks)
    print("StudyGround ready. Ask a question from your notes (type 'exit' to quit).\n")

    while True:
        query = input("You: ").strip()
        if query.lower() in {"exit", "quit"}:
            break
        if not query:
            continue
        print("\n" + answer_question(query, chunks, idf) + "\n")


if __name__ == "__main__":
    main()
