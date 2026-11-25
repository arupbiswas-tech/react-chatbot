# API Contract

## POST /ingest
Request: multipart file upload (pdf, txt)
Response: { "document_id": str, "chunks": int }

## GET /health
Response: { "status": "ok" }

## Errors (all endpoints)
Response: { "detail": str }  (HTTP 4xx/5xx; 422 for validation, 502/503 for LLM failures)

## POST /chat
Request: { "question": str, "top_k"?: int }
Response: { "answer": str, "sources": [{ "source": str, "page": int|null, "snippet": str }] }