from __future__ import annotations

from pathlib import Path
from hybrid_rag import HybridRAGIndex, load_chunks

CASES = [
    ("What is the return window for SKU-104?", "doc_sku_104", False),
    ("What is the restocking fee on opened appliances?", "doc_ret_01", False),
    ("Where should live inventory counts come from?", "doc_pos_02", False),
    ("What is the CEO's home address?", None, True),
]


def main() -> None:
    data_file = Path(__file__).parent / "data" / "sample_docs.jsonl"
    index = HybridRAGIndex(load_chunks(data_file))

    passed = 0
    for query, expected_doc, expect_abstain in CASES:
        out = index.answer(query)
        ok = (
            out["abstained"] == expect_abstain
            if expect_abstain
            else (not out["abstained"] and expected_doc in out["citations"])
        )
        passed += int(ok)
        print(f"[{'PASS' if ok else 'FAIL'}] {query} -> {out}")

    print(f"\nScore: {passed}/{len(CASES)}")


if __name__ == "__main__":
    main()
