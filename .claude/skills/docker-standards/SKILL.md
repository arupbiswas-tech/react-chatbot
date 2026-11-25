---
name: docker-standards
description: Standards for Dockerfiles, .dockerignore and docker-compose.yml in this monorepo (api/ and web/). Use whenever creating, editing, or debugging containers, images, or compose configuration.
---

# Docker Standards

## Layout
- api/Dockerfile, web/Dockerfile, one .dockerignore per service, docker-compose.yml at the repo root

## Images
- api: python:3.12-slim, uv from the official image, `uv sync --frozen --no-dev`
- web: multi-stage; node builds, nginx serves dist/

## Rules
- Run as a non-root user in the final stage.
- Copy dependency files first (pyproject.toml, uv.lock / package.json, lockfile), then source, for layer caching.
- Pin base image tags to a major/minor version; never use `latest`. This includes the uv image (ghcr.io/astral-sh/uv:<version>). Verify a tag exists (`docker manifest inspect <image>`) before using it.
- Never copy .env into an image; pass secrets at runtime with env_file.
- .dockerignore excludes .env*, .venv, node_modules, dist, chroma_data, __pycache__ (keep .env.example). This also keeps web/.env.local out of the build.
- Mutable data lives in /data (CHROMA_PATH=/data/chroma, HF_HOME=/data/hf). Create and chown these dirs to the non-root user in the image before volumes mount, or ingestion fails with permission errors.
- Persist data with named volumes: chroma_data and the model cache (hf_cache).
- Every service has a healthcheck, using tools already in the image: python urllib for api (no curl in slim), wget for nginx. Use 127.0.0.1, not localhost (nginx listens on IPv4 only).
- The api healthcheck sets a generous start_period (180s): the embedding model loads, and on first run downloads, at startup.
- web waits for api via depends_on: condition: service_healthy.
- Vite variables (VITE_*) are build args, not runtime env; the static site cannot change them after build.
- The browser calls the api directly: the api's CORS_ORIGINS must include the web origin (http://localhost:8080) and, for local development against the container, the Vite dev origin (http://localhost:5173); VITE_API_URL points at the api's published port. A browser error like "Cannot reach the server" while `curl` works usually means a missing CORS origin.
- The web build stage uses a Debian-based Node image (node:<ver>-slim), not alpine, so npm's platform-specific native binaries match the lockfile. The runtime stage is nginx-unprivileged (non-root, port 8080).
- Never run plain `docker compose config` while env_file is set: it prints secrets. Use `docker compose config --quiet`.

## Done checklist
- `docker compose config --quiet` passes
- `docker compose build` succeeds
- `docker compose up` brings both services to healthy
- Ingest, `docker compose down` (never -v), `up` again, and the document is still answerable
- No secrets in any image layer (`docker history --no-trunc` shows none) and no .env file inside the image
- Containers run as non-root (`id -u` is not 0)