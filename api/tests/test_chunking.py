import pytest

from app.services.ingestion import chunk_text, clean_text


def test_clean_text_collapses_whitespace():
    assert clean_text("  hello \n\n  world\t!  ") == "hello world !"


def test_short_text_is_a_single_chunk():
    assert chunk_text("short text", size=800, overlap=100) == ["short text"]


def test_empty_text_has_no_chunks():
    assert chunk_text("", size=800, overlap=100) == []


def test_chunks_never_exceed_size():
    text = " ".join(f"word{i}" for i in range(500))
    chunks = chunk_text(text, size=200, overlap=40)
    assert max(len(c) for c in chunks) <= 200


def test_consecutive_chunks_overlap():
    text = " ".join(f"word{i}" for i in range(500))
    chunks = chunk_text(text, size=200, overlap=40)
    # The end of one chunk reappears at the start of the next
    tail_word = chunks[0].split()[-1]
    assert tail_word in chunks[1]


def test_no_text_is_lost():
    words = [f"word{i}" for i in range(500)]
    chunks = chunk_text(" ".join(words), size=200, overlap=40)
    seen = set(" ".join(chunks).split())
    assert seen == set(words)


def test_long_text_without_spaces_still_terminates():
    chunks = chunk_text("x" * 2000, size=300, overlap=50)
    assert len(chunks) > 1
    assert all(len(c) <= 300 for c in chunks)


def test_overlap_not_smaller_than_size_is_rejected():
    with pytest.raises(ValueError):
        chunk_text("anything", size=100, overlap=100)
