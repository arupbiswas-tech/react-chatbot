---
name: testing-standards
description: Testing standards for this monorepo - pytest for api/ and Vitest for web/. Use whenever writing, changing, running, or fixing tests, and after changing logic in api/app/services, api/app/routers, web/src/services, or web/src/hooks.
---

# Testing Standards

## Where tests live
- api: api/tests/test_<module>.py (pytest)
- web: next to the code, <Name>.test.ts(x) (Vitest)

## Running (WSL, where Node and uv live)
- api: `cd api && UV_PROJECT_ENVIRONMENT="$HOME/.venvs/rag-chatbot-api" UV_LINK_MODE=copy uv run pytest`
- web: `cd web && npm test`
- Test dependencies are dev dependencies only (`uv add --dev`, `npm install -D`); never in runtime dependencies or Docker images.

## Rules
- Unit tests never call Groq, never need GROQ_API_KEY, and never touch the network.
- Never load the real embedding model or open the real Chroma store in tests. Patch `embed_texts` and `get_collection` where they are *used* (e.g. `app.services.ingestion.get_collection`).
- Keep the suite fast: api under ~10 s (measured: ~2 s). Do not import torch/sentence-transformers at module level in app code; import them lazily so tests stay fast.
- web: Vitest defaults to the `node` environment; opt a file into jsdom with `// @vitest-environment jsdom` only when it renders hooks/components. Under WSL on /mnt/d the web suite takes 30-60 s almost entirely from slow disk I/O (tests themselves run in ~100 ms); keeping the repo on WSL's own filesystem fixes this.
- Test behavior (inputs -> outputs, status codes, rendered text), not implementation details.
- One behavior per test; name it for the behavior: `test_idk_answer_returns_no_sources`.
- Arrange / act / assert, with no logic (loops, conditionals) inside a test.
- Every bug fix ships with a regression test that fails without the fix.
- API tests use FastAPI's TestClient without entering the app lifespan (so no model load).
- Frontend tests mock `fetch`, never a real API, and cover both shapes of FastAPI `detail` (string and list).

## Must-have regression tests (real bugs from this project)
- "I don't know" answers return an empty sources list.
- Off-topic questions (no chunks within max_distance) skip the LLM call.
- 422 validation errors have a list `detail`; the UI shows a readable message.
- Uploads: wrong extension -> 415, oversize -> 413, no extractable text -> 422.

## Done checklist
- All tests pass in WSL
- New or changed logic has tests, including the failure path
- No test needs a network connection or a secret
