import json
import math
import re
from collections import Counter
from pathlib import Path

MIN_SCORE_THRESHOLD = 0.18


def tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


def compute_idf(chunks: list[dict]) -> dict[str, float]:
    n_docs = len(chunks)
    df: Counter[str] = Counter()
    for c in chunks:
        tokens = c.get("tokens") or tokenize(c.get("text", ""))
        for t in set(tokens):
            df[t] += 1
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


def run_eval(index_path: Path = Path("index.json"), queries_path: Path = Path("eval_queries.json")) -> dict:
    if not index_path.exists():
        raise FileNotFoundError("index.json not found. Run `python indexer.py` first.")
    chunks = json.loads(index_path.read_text(encoding="utf-8"))
    queries = json.loads(queries_path.read_text(encoding="utf-8"))
    idf = compute_idf(chunks)

    results = []
    passed = 0
    abstain_correct = 0
    abstain_total = 0
    source_correct = 0
    source_total = 0

    for item in queries:
        q_tokens = tokenize(item["query"])
        scored = sorted(
            ((score_chunk(q_tokens, c.get("tokens") or tokenize(c.get("text", "")), idf), c) for c in chunks),
            key=lambda x: x[0],
            reverse=True,
        )
        best_score, best_chunk = scored[0] if scored else (0.0, {})
        abstained = best_score < MIN_SCORE_THRESHOLD
        source = best_chunk.get("source")
        heading = best_chunk.get("heading", "")

        if item["expected_abstain"]:
            abstain_total += 1
            ok = abstained
            if ok:
                abstain_correct += 1
        else:
            source_total += 1
            expected_h = (item.get("expected_heading_contains") or "").lower()
            ok = (not abstained) and (source == item["expected_source"]) and (expected_h in heading.lower())
            if ok:
                source_correct += 1

        if ok:
            passed += 1

        results.append({
            "id": item["id"],
            "query": item["query"],
            "score": round(best_score, 4),
            "abstained": abstained,
            "source": None if abstained else source,
            "heading": None if abstained else heading,
            "passed": ok,
        })

    report = {
        "threshold": MIN_SCORE_THRESHOLD,
        "total": len(queries),
        "passed": passed,
        "pass_rate": round(passed / len(queries), 4) if queries else 0.0,
        "abstention_accuracy": round(abstain_correct / abstain_total, 4) if abstain_total else None,
        "source_hit_rate": round(source_correct / source_total, 4) if source_total else None,
        "results": results,
    }
    return report


def main() -> None:
    report = run_eval()
    Path("eval_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"Eval: {report['passed']}/{report['total']} passed (rate={report['pass_rate']:.2f})")
    for r in report["results"]:
        status = "PASS" if r["passed"] else "FAIL"
        print(f"  [{status}] {r['id']} | score={r['score']:.2f} | abstained={r['abstained']} | src={r['source']}")


if __name__ == "__main__":
    main()
