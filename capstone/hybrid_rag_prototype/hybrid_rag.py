from __future__ import annotations

import hashlib
import json
import math
import os
import re
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any


TOKEN_RE = re.compile(r"[a-z0-9_-]+")


@dataclass
class Chunk:
    doc_id: str
    source: str
    title: str
    text: str


def tokenize(text: str) -> list[str]:
    return TOKEN_RE.findall(text.lower())


def local_hash_embedding(text: str, dim: int = 256) -> list[float]:
    vec = [0.0] * dim
    tokens = tokenize(text)
    if not tokens:
        return vec
    for tok in tokens:
        digest = hashlib.sha256(tok.encode("utf-8")).digest()
        idx = int.from_bytes(digest[:4], "big") % dim
        sign = 1.0 if (digest[4] % 2 == 0) else -1.0
        vec[idx] += sign
    norm = math.sqrt(sum(x * x for x in vec)) or 1.0
    return [x / norm for x in vec]


def fetch_embeddings(texts: list[str], dim: int = 256) -> list[list[float]]:
    api_key = os.getenv("OPENROUTER_API_KEY") or os.getenv("OPENAI_API_KEY")
    model = os.getenv("EMBEDDING_MODEL", "openai/text-embedding-3-small")
    base_url = os.getenv("EMBEDDING_BASE_URL", "https://openrouter.ai/api/v1/embeddings")
    if not api_key:
        return [local_hash_embedding(t, dim=dim) for t in texts]

    payload = json.dumps({"model": model, "input": texts}).encode("utf-8")
    req = urllib.request.Request(
        base_url,
        data=payload,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    vectors = [row["embedding"] for row in data["data"]]
    normed: list[list[float]] = []
    for vec in vectors:
        norm = math.sqrt(sum(x * x for x in vec)) or 1.0
        normed.append([x / norm for x in vec])
    return normed


def cosine_sim(a: list[float], b: list[float]) -> float:
    return sum(x * y for x, y in zip(a, b))


class HybridRAGIndex:
    def __init__(self, chunks: list[Chunk], k1: float = 1.5, b: float = 0.75) -> None:
        self.chunks = chunks
        self.k1 = k1
        self.b = b
        self.doc_tokens = [tokenize(f"{c.title} {c.text}") for c in chunks]
        self.doc_lens = [len(t) for t in self.doc_tokens]
        self.avgdl = (sum(self.doc_lens) / len(self.doc_lens)) if self.doc_lens else 1.0

        df: dict[str, int] = {}
        for toks in self.doc_tokens:
            for tok in set(toks):
                df[tok] = df.get(tok, 0) + 1
        n_docs = len(chunks)
        self.idf = {
            tok: math.log(1.0 + (n_docs - freq + 0.5) / (freq + 0.5))
            for tok, freq in df.items()
        }

        corpus_texts = [f"{c.title}\n{c.text}" for c in chunks]
        self.embeddings = fetch_embeddings(corpus_texts) if chunks else []

    def _bm25_scores(self, query: str) -> list[float]:
        q_tokens = tokenize(query)
        scores = [0.0] * len(self.chunks)
        for i, toks in enumerate(self.doc_tokens):
            if not toks:
                continue
            tf: dict[str, int] = {}
            for tok in toks:
                tf[tok] = tf.get(tok, 0) + 1
            denom_base = self.k1 * (1.0 - self.b + self.b * (self.doc_lens[i] / self.avgdl))
            s = 0.0
            for tok in q_tokens:
                if tok not in tf or tok not in self.idf:
                    continue
                f = tf[tok]
                s += self.idf[tok] * ((f * (self.k1 + 1.0)) / (f + denom_base))
            scores[i] = s
        return scores

    def search(self, query: str, top_k: int = 3, rrf_k: int = 60) -> list[dict[str, Any]]:
        if not self.chunks:
            return []

        bm25 = self._bm25_scores(query)
        q_emb = fetch_embeddings([query])[0]
        dense = [cosine_sim(q_emb, emb) for emb in self.embeddings]

        bm25_ranks = {
            idx: rank
            for rank, idx in enumerate(
                sorted(range(len(self.chunks)), key=lambda i: bm25[i], reverse=True)
            )
        }
        dense_ranks = {
            idx: rank
            for rank, idx in enumerate(
                sorted(range(len(self.chunks)), key=lambda i: dense[i], reverse=True)
            )
        }

        fused: list[tuple[int, float]] = []
        for i in range(len(self.chunks)):
            rrf = (1.0 / (rrf_k + bm25_ranks[i] + 1)) + (1.0 / (rrf_k + dense_ranks[i] + 1))
            fused.append((i, rrf))
        fused.sort(key=lambda pair: pair[1], reverse=True)

        results: list[dict[str, Any]] = []
        for idx, rrf_score in fused[:top_k]:
            c = self.chunks[idx]
            results.append(
                {
                    "doc_id": c.doc_id,
                    "source": c.source,
                    "title": c.title,
                    "rrf_score": round(rrf_score, 5),
                    "bm25_score": round(bm25[idx], 4),
                    "dense_score": round(dense[idx], 4),
                    "snippet": c.text,
                }
            )
        return results

    def answer(self, query: str, min_rrf: float = 0.025) -> dict[str, Any]:
        hits = self.search(query, top_k=2)
        if not hits or hits[0]["rrf_score"] < min_rrf:
            return {
                "query": query,
                "abstained": True,
                "reason": "Insufficient retrieval confidence; route to human or read-only SQL tool.",
                "citations": [],
            }
        top = hits[0]
        if top["rrf_score"] < min_rrf or (top["bm25_score"] <= 0.0 and top["dense_score"] <= 0.05):
            return {
                "query": query,
                "abstained": True,
                "reason": "Insufficient lexical/semantic signal; route to human or read-only SQL tool.",
                "citations": [],
            }
        return {
            "query": query,
            "abstained": False,
            "answer": f"[{top['doc_id']}] {top['snippet']}",
            "citations": [top["doc_id"]],
            "candidates": hits,
        }
        top = hits[0]
        return {
            "query": query,
            "abstained": False,
            "answer": f"[{top['doc_id']}] {top['snippet']}",
            "citations": [top["doc_id"]],
            "candidates": hits,
        }


def load_chunks(jsonl_path: Path) -> list[Chunk]:
    chunks: list[Chunk] = []
    with jsonl_path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)
            chunks.append(
                Chunk(
                    doc_id=row["id"],
                    source=row["source"],
                    title=row["title"],
                    text=row["text"],
                )
            )
    return chunks


if __name__ == "__main__":
    data_file = Path(__file__).parent / "data" / "sample_docs.jsonl"
    index = HybridRAGIndex(load_chunks(data_file))
    for q in [
        "SKU-104 return window",
        "live warehouse stock count",
        "restocking fee for opened blender",
    ]:
        print(json.dumps(index.answer(q), indent=2))
