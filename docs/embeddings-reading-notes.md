# Reading Notes — Embeddings and Semantic Search

## Why embeddings?
Keyword search only matches exact words. Semantic search turns text into
dense vectors (embeddings) so that a query like "where can I find a quiet
cafe to work from" can match a document about coworking spaces even if it
never uses the words in the query.

## The model used here
`sentence-transformers/all-MiniLM-L6-v2` — a small, fast embedding model
(about 80 MB, 384-dimensional output). It is good enough for a demo and
runs on CPU in well under a second per query, but it is not state of the
art: larger models rank long or technical documents more accurately.

## How retrieval works in this project
1. Documents in `docs/` are split into paragraph-sized chunks.
2. Each chunk is embedded once and stored in an index file (`index.npz`).
3. At query time the query is embedded the same way, cosine similarity is
   computed against every chunk, and the top-k chunks are returned with
   their scores and a short snippet.

## Limits of this approach
- No re-ranking step: ranking is pure cosine similarity, so near-duplicates
  can crowd the top results.
- Chunking is naive (paragraph splits); a long paragraph that mixes topics
  gets one vector for all of them.
- The index is rebuilt from scratch on every re-index; fine for dozens of
  documents, not for millions.
