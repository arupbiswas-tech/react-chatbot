# RAG Chatbot API (FastAPI)

Endpoints follow `.claude/skills/rag-architecture/api-contract.md`:
`GET /health`, `POST /ingest`, `POST /chat`. Interactive docs: http://localhost:8000/docs

## Run locally (WSL)

Run these inside WSL (Ubuntu), from the `api` folder.

This project uses [uv](https://docs.astral.sh/uv/). Dependencies are in `pyproject.toml`
and pinned in `uv.lock`. There is no `requirements.txt`, and you don't activate a venv.

```bash
cd /mnt/d/Claude/projects/react-chatbot/api
```

Keep the virtual environment on WSL's own filesystem (much faster than `/mnt/d`), and let
uv copy files instead of hard-linking across filesystems. Set these once per shell session
(or add them to `~/.bashrc`):

```bash
export UV_PROJECT_ENVIRONMENT="$HOME/.venvs/rag-chatbot-api"
export UV_LINK_MODE=copy
```

Install everything (uv downloads Python 3.12 if needed, and creates `uv.lock` on first run):

```bash
uv sync
```

Configure secrets: `api/.env` must contain `GROQ_API_KEY` and `GROQ_MODEL`
(see `.env.example`).

```bash
WATCHFILES_FORCE_POLLING=true uv run uvicorn app.main:app --reload --port 8000
```

`WATCHFILES_FORCE_POLLING` makes auto-reload work for files on a Windows drive (`/mnt/d`).
The first start downloads the embedding model, so it takes a while.

## Managing dependencies

```bash
uv add <package>      # add (updates pyproject.toml and uv.lock)
uv remove <package>   # remove
uv sync --frozen      # install exactly what uv.lock says (CI / Docker)
```

Commit `uv.lock`. Never use `pip install`.

## Quick test

```bash
curl http://localhost:8000/health
```

```bash
curl -F "file=@some-document.pdf" http://localhost:8000/ingest
```

```bash
curl -X POST http://localhost:8000/chat -H "Content-Type: application/json" -d '{"question":"What is this document about?"}'
```

## Layout

- `app/routers/` HTTP endpoints only
- `app/services/` ingestion, retrieval, generation, rag (orchestration), vectorstore
- `app/schemas/` Pydantic models
- `app/core/` settings and logging

Tunables (chunk size, top-k, distance cut-off, models) live in `app/core/config.py`.
