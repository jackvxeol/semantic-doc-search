#!/usr/bin/env python3
"""Web UI + API for semantic document search.

Usage:
    python app.py            # serves http://127.0.0.1:8000

Endpoints:
    GET  /              search page (static/index.html)
    GET  /search?q=...  JSON: {"query": ..., "results": [{rank, score, doc, snippet}]}
"""

from functools import lru_cache
from pathlib import Path

import numpy as np
from fastapi import FastAPI, Query
from fastapi.responses import FileResponse
from sentence_transformers import SentenceTransformer

BASE_DIR = Path(__file__).parent
INDEX_PATH = BASE_DIR / "index.npz"
MODEL_NAME = "all-MiniLM-L6-v2"

app = FastAPI(title="docsearch — semantic document search")


@lru_cache(maxsize=1)
def _resources():
    if not INDEX_PATH.exists():
        raise RuntimeError(f"Index not found: {INDEX_PATH}. Run `python index.py` first.")
    data = np.load(INDEX_PATH, allow_pickle=False)
    model = SentenceTransformer(MODEL_NAME)
    return model, data["embeddings"], data["docs"], data["texts"]


@app.get("/")
def root():
    return FileResponse(BASE_DIR / "static" / "index.html")


@app.get("/search")
def search_api(q: str = Query(..., min_length=1), top: int = Query(5, ge=1, le=20)):
    model, embeddings, docs, texts = _resources()
    query_vec = model.encode([q], normalize_embeddings=True,
                             show_progress_bar=False)[0]
    scores = embeddings @ query_vec
    order = np.argsort(-scores)[:top]
    results = [
        {
            "rank": i + 1,
            "score": round(float(scores[idx]), 4),
            "doc": str(docs[idx]),
            "snippet": " ".join(str(texts[idx]).split()),
        }
        for i, idx in enumerate(order)
    ]
    return {"query": q, "results": results}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000)
