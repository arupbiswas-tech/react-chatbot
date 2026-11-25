import pytest

from app.services import ingestion
from app.services.ingestion import IngestionError, extract_pages, ingest_document
from tests.conftest import FakeCollection


def test_txt_file_has_one_page_without_a_page_number():
    pages = extract_pages("notes.txt", b"hello world")
    assert pages == [(None, "hello world")]


def test_unsupported_extension_is_rejected():
    with pytest.raises(IngestionError):
        extract_pages("report.docx", b"data")


def test_ingest_txt_stores_chunks_with_source_metadata(monkeypatch, fake_embed):
    collection = FakeCollection()
    monkeypatch.setattr(ingestion, "get_collection", lambda: collection)

    result = ingest_document("notes.txt", b"alpha beta gamma delta")

    assert result.chunks == 1
    stored = collection.added[0]
    assert stored["documents"] == ["alpha beta gamma delta"]
    assert stored["metadatas"][0]["source"] == "notes.txt"
    assert stored["metadatas"][0]["document_id"] == result.document_id
    assert "page" not in stored["metadatas"][0]  # .txt has no pages


def test_ingest_uses_only_the_file_name_not_a_path(monkeypatch, fake_embed):
    collection = FakeCollection()
    monkeypatch.setattr(ingestion, "get_collection", lambda: collection)

    ingest_document("../../etc/notes.txt", b"some text here")

    assert collection.added[0]["metadatas"][0]["source"] == "notes.txt"


def test_file_without_extractable_text_is_rejected(monkeypatch, fake_embed):
    monkeypatch.setattr(ingestion, "get_collection", lambda: FakeCollection())

    with pytest.raises(IngestionError):
        ingest_document("blank.txt", b"   \n  ")


def test_chunk_ids_are_unique(monkeypatch, fake_embed):
    collection = FakeCollection()
    monkeypatch.setattr(ingestion, "get_collection", lambda: collection)
    long_text = " ".join(f"word{i}" for i in range(1000)).encode()

    ingest_document("long.txt", long_text)

    ids = collection.added[0]["ids"]
    assert len(ids) == len(set(ids)) > 1
