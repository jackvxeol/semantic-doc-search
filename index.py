#!/usr/bin/env python3
"""Build (or rebuild) the embedding index for the documents in docs/.

Usage:
    python index.py [--docs docs] [--out index.npz]

The index stores one embedding per chunk, plus the chunk text and the
source document for each chunk. Re-run after adding or editing documents.
"""

import argparse
import json
import re
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer

MODEL_NAME = "all-MiniLM-L6-v2"

# Chunks longer than this (characters) are split at sentence boundaries so
# that one vector does not have to cover a whole wall of text.
MAX_CHUNK_CHARS = 800


def split_chunks(text: str) -> list[str]:
    """Split document text into paragraph-sized chunks."""
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    chunks: list[str] = []
    for para in paragraphs:
        if len(para) <= MAX_CHUNK_CHARS:
            chunks.append(para)
            continue
        # Long paragraph: split into sentences, then greedily re-pack.
        sentences = re.split(r"(?<=[.!?])\s+", para)
        buf = ""
        for sentence in sentences:
            if buf and len(buf) + len(sentence) + 1 > MAX_CHUNK_CHARS:
                chunks.append(buf)
                buf = sentence
            else:
                buf = f"{buf} {sentence}".strip()
        if buf:
            chunks.append(buf)
    return chunks


def load_documents(docs_dir: Path) -> list[dict]:
    """Read .md/.txt files under docs_dir and return chunk records."""
    records: list[dict] = []
    files = sorted(p for p in docs_dir.rglob("*")
                   if p.is_file() and p.suffix.lower() in {".md", ".txt"})
    if not files:
        raise SystemExit(f"No .md/.txt documents found in {docs_dir}")
    for path in files:
        text = path.read_text(encoding="utf-8")
        for chunk in split_chunks(text):
            records.append({
                "doc": path.relative_to(docs_dir).as_posix(),
                "text": chunk,
            })
    return records


def build_index(docs_dir: Path, out_path: Path) -> None:
    records = load_documents(docs_dir)
    texts = [f"{r['doc']}\n{r['text']}" for r in records]
    print(f"Loading model {MODEL_NAME} ...")
    model = SentenceTransformer(MODEL_NAME)
    print(f"Encoding {len(records)} chunks from "
          f"{len({r['doc'] for r in records})} documents ...")
    embeddings = model.encode(texts, normalize_embeddings=True,
                              show_progress_bar=False)
    embeddings = np.asarray(embeddings, dtype=np.float32)
    np.savez_compressed(
        out_path,
        embeddings=embeddings,
        docs=np.array([r["doc"] for r in records]),
        texts=np.array([r["text"] for r in records]),
    )
    print(f"Wrote {out_path} ({embeddings.shape[0]} chunks, "
          f"{embeddings.shape[1]} dims)")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--docs", type=Path, default=Path(__file__).parent / "docs")
    parser.add_argument("--out", type=Path, default=Path(__file__).parent / "index.npz")
    args = parser.parse_args()
    build_index(args.docs, args.out)


if __name__ == "__main__":
    main()
