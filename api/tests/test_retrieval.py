from app.services import retrieval
from app.services.retrieval import retrieve
from tests.conftest import FakeCollection


def _result(distances, pages=None):
    pages = pages or [None] * len(distances)
    return {
        "documents": [[f"chunk {i}" for i in range(len(distances))]],
        "metadatas": [
            [
                {"source": "doc.pdf", **({"page": p} if p is not None else {})}
                for p in pages
            ]
        ],
        "distances": [distances],
    }


def test_empty_store_returns_nothing(monkeypatch, fake_embed):
    monkeypatch.setattr(retrieval, "get_collection", lambda: FakeCollection(stored=0))
    assert retrieve("anything", top_k=4) == []


def test_chunks_beyond_max_distance_are_dropped(monkeypatch, fake_embed):
    collection = FakeCollection(query_result=_result([0.4, 0.7, 0.95]), stored=10)
    monkeypatch.setattr(retrieval, "get_collection", lambda: collection)
    monkeypatch.setattr(retrieval.get_settings(), "max_distance", 0.8)

    chunks = retrieve("question", top_k=3)

    assert [c.text for c in chunks] == ["chunk 0", "chunk 1"]


def test_off_topic_question_retrieves_nothing(monkeypatch, fake_embed):
    # Real off-topic distances observed were all >= ~0.84
    collection = FakeCollection(query_result=_result([0.86, 0.87, 0.9]), stored=10)
    monkeypatch.setattr(retrieval, "get_collection", lambda: collection)
    monkeypatch.setattr(retrieval.get_settings(), "max_distance", 0.8)

    assert retrieve("who won the world cup", top_k=3) == []


def test_page_number_is_preserved_and_missing_page_is_none(monkeypatch, fake_embed):
    collection = FakeCollection(query_result=_result([0.3, 0.4], pages=[12, None]), stored=5)
    monkeypatch.setattr(retrieval, "get_collection", lambda: collection)

    chunks = retrieve("question", top_k=2)

    assert [c.page for c in chunks] == [12, None]
    assert chunks[0].source == "doc.pdf"
