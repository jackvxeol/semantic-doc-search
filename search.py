#!/usr/bin/env python3
"""Search the document index from the command line.

Usage:
    python search.py "your query" [--top 5] [--index index.npz]

Prints the top-k chunks ranked by cosine similarity, with score, source
document, and a text snippet for each hit.
"""

import argparse
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer

MODEL_NAME = "all-MiniLM-L6-v2"


def load_index(index_path: Path):
    data = np.load(index_path, allow_pickle=False)
    return data["embeddings"], data["docs"], data["texts"]


def search(query: str, index_path: Path, top_k: int = 5) -> list[dict]:
    embeddings, docs, texts = load_index(index_path)
    model = SentenceTransformer(MODEL_NAME)
    query_vec = model.encode([query], normalize_embeddings=True,
                             show_progress_bar=False)[0]
    # Embeddings and query are L2-normalized, so the dot product is the
    # cosine similarity.
    scores = embeddings @ query_vec
    order = np.argsort(-scores)[:top_k]
    return [
        {
            "rank": i + 1,
            "score": float(scores[idx]),
            "doc": str(docs[idx]),
            "snippet": str(texts[idx]),
        }
        for i, idx in enumerate(order)
    ]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query")
    parser.add_argument("--top", type=int, default=5)
    parser.add_argument("--index", type=Path,
                        default=Path(__file__).parent / "index.npz")
    args = parser.parse_args()
    if not args.index.exists():
        raise SystemExit(f"Index not found: {args.index}. Run `python index.py` first.")
    results = search(args.query, args.index, args.top)
    print(f'Query: "{args.query}"\n')
    for r in results:
        snippet = " ".join(r["snippet"].split())
        if len(snippet) > 240:
            snippet = snippet[:237] + "..."
        print(f"{r['rank']}. [{r['score']:.4f}] {r['doc']}")
        print(f"   {snippet}\n")


if __name__ == "__main__":
    main()
