"""Shared fakes. Tests never load the embedding model, open Chroma, or call Groq."""

import pytest


class FakeCollection:
    """Minimal stand-in for a Chroma collection."""

    def __init__(self, query_result=None, stored=0):
        self.added: list[dict] = []
        self._query_result = query_result
        self._stored = stored

    def add(self, *, ids, documents, embeddings, metadatas):
        self.added.append(
            {"ids": ids, "documents": documents, "embeddings": embeddings, "metadatas": metadatas}
        )

    def count(self) -> int:
        return self._stored

    def query(self, **_kwargs):
        return self._query_result


@pytest.fixture
def fake_embed(monkeypatch):
    """Replace embed_texts everywhere it is imported with a cheap deterministic fake."""

    def _embed(texts):
        return [[0.0, 1.0] for _ in texts]

    monkeypatch.setattr("app.services.ingestion.embed_texts", _embed)
    monkeypatch.setattr("app.services.retrieval.embed_texts", _embed)
    return _embed
