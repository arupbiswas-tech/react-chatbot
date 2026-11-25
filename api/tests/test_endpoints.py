"""HTTP-level tests. TestClient is used without `with`, so the app lifespan
(which loads the embedding model) never runs."""

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.routers import chat as chat_router
from app.routers import ingest as ingest_router
from app.schemas.chat import ChatResponse, SourceOut
from app.services.generation import GenerationError, LLMNotConfiguredError
from app.services.ingestion import IngestionError, IngestResult


@pytest.fixture
def client():
    return TestClient(app)


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_chat_returns_answer_and_sources(client, monkeypatch):
    async def fake_answer(question, top_k=None):
        return ChatResponse(
            answer="Under 800 ms.",
            sources=[SourceOut(source="bank.pdf", page=7, snippet="...")],
        )

    monkeypatch.setattr(chat_router, "answer_question", fake_answer)

    response = client.post("/chat", json={"question": "how fast?"})

    assert response.status_code == 200
    assert response.json() == {
        "answer": "Under 800 ms.",
        "sources": [{"source": "bank.pdf", "page": 7, "snippet": "..."}],
    }


def test_blank_question_is_rejected_with_a_list_detail(client):
    response = client.post("/chat", json={"question": "   "})

    assert response.status_code == 422
    assert isinstance(response.json()["detail"], list)  # the UI must handle this shape


def test_missing_question_is_rejected(client):
    assert client.post("/chat", json={}).status_code == 422


def test_unconfigured_llm_returns_503_with_a_string_detail(client, monkeypatch):
    async def fail(question, top_k=None):
        raise LLMNotConfiguredError("The language model is not configured.")

    monkeypatch.setattr(chat_router, "answer_question", fail)

    response = client.post("/chat", json={"question": "hi"})

    assert response.status_code == 503
    assert isinstance(response.json()["detail"], str)


def test_llm_failure_returns_502(client, monkeypatch):
    async def fail(question, top_k=None):
        raise GenerationError("The language model request failed.")

    monkeypatch.setattr(chat_router, "answer_question", fail)

    assert client.post("/chat", json={"question": "hi"}).status_code == 502


def test_ingest_rejects_wrong_extension(client):
    response = client.post("/ingest", files={"file": ("report.docx", b"data")})
    assert response.status_code == 415


def test_ingest_rejects_oversize_file(client, monkeypatch):
    monkeypatch.setattr(ingest_router.get_settings(), "max_upload_mb", 0)

    response = client.post("/ingest", files={"file": ("notes.txt", b"some bytes")})

    assert response.status_code == 413


def test_ingest_without_extractable_text_returns_422(client, monkeypatch):
    def fail(filename, data):
        raise IngestionError("No extractable text found.")

    monkeypatch.setattr(ingest_router, "ingest_document", fail)

    response = client.post("/ingest", files={"file": ("empty.txt", b"x")})

    assert response.status_code == 422
    assert response.json()["detail"] == "No extractable text found."


def test_ingest_success_returns_document_id_and_chunk_count(client, monkeypatch):
    monkeypatch.setattr(
        ingest_router, "ingest_document", lambda filename, data: IngestResult("abc123", 5)
    )

    response = client.post("/ingest", files={"file": ("notes.txt", b"hello world")})

    assert response.status_code == 200
    assert response.json() == {"document_id": "abc123", "chunks": 5}
