---
name: rag-architecture
description: Architecture and rules for the RAG pipeline in api/ (FastAPI + Python). Use whenever building or changing document ingestion, chunking, embeddings, vector search, retrieval, prompt construction, or the /chat and /ingest endpoints.
---

# RAG Architecture

## Pipeline (always in this order)
1. Ingest: load document -> clean text
2. Chunk: split into overlapping chunks
3. Embed: convert chunks to vectors
4. Store: save vectors + metadata in the vector DB
5. Retrieve: embed the question, fetch top-k similar chunks
6. Generate: send question + retrieved chunks to the LLM
7. Respond: return answer + sources

## Structure (inside api/app)
- routers/   -> HTTP endpoints only, no business logic
- services/  -> ingestion.py, retrieval.py, generation.py, rag.py (orchestrates retrieve -> generate), vectorstore.py (embedder + Chroma access)
- core/      -> config.py (settings from env), logging
- schemas/   -> Pydantic request/response models

## Rules
- Chunks: ~800 characters, ~100 overlap; always keep source + page in metadata.
- Retrieval: top-k = 4 by default, configurable via settings.
- The prompt must tell the LLM to answer ONLY from the provided context
  and to say "I don't know" when the context is insufficient.
- Every answer returns the sources it used. If the model declines ("I don't know"), return no sources.
- max_distance (cosine) skips the LLM call when nothing relevant is retrieved. Tune it from the distances logged by retrieval.py (currently 0.8: useful chunks <= ~0.70, off-topic >= ~0.84) and re-check when the embedding model or corpus changes.
- Secrets (API keys) come from environment variables; never hard-code or commit.
- Model names, chunk size, and top-k live in config.py, not in function bodies.
- Endpoints are async and validated with Pydantic.

## Details
- Before adding or changing an endpoint or its request/response shape, read api-contract.md

## Stack decisions
- Vector DB: ChromaDB (persistent, path from settings)
- Embeddings: sentence-transformers, run locally (Groq has no embeddings endpoint); model name in config.py
- LLM: Groq API via the `groq` SDK (use AsyncGroq in async endpoints)
- Env vars (in api/.env, never committed): GROQ_API_KEY, GROQ_MODEL
- PDF parsing: pypdf (keep page numbers)
- Blocking calls (embedding, Chroma) run in a threadpool so async endpoints stay responsive

## Packaging (uv)
- Package manager is uv. Dependencies live in api/pyproject.toml; api/uv.lock is committed.
- Never use pip or requirements.txt. Add deps with `uv add <pkg>`, remove with `uv remove <pkg>`.
- Python version is pinned in api/.python-version (3.12); requires-python stays below 3.14.
- torch comes from the CPU-only index on Linux (configured in pyproject.toml), never the CUDA build.
- Run commands through uv: `uv sync`, `uv run uvicorn app.main:app --reload --port 8000`.
- Docker builds use `uv sync --frozen --no-dev` so the image matches uv.lock exactly.

## Done checklist
- `uv sync --frozen` succeeds from a clean checkout
- A question about an ingested doc returns an answer with sources
- A question outside the docs returns "I don't know"
- No secrets in code