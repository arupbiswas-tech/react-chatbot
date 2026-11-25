import asyncio

from app.services import rag
from app.services.generation import NO_ANSWER
from app.services.rag import _is_no_answer, answer_question
from app.services.retrieval import RetrievedChunk

CHUNK = RetrievedChunk(text="Voice agents should respond in under 800 ms.", source="bank.pdf", page=7, distance=0.5)


def test_exact_idk_is_recognised():
    assert _is_no_answer(NO_ANSWER)


def test_idk_with_extra_text_or_spacing_is_recognised():
    assert _is_no_answer("  I don't know based on the provided documents. However...")


def test_a_real_answer_is_not_idk():
    assert not _is_no_answer("Under 800 ms.")


def test_idk_answer_returns_no_sources(monkeypatch):
    monkeypatch.setattr(rag, "retrieve", lambda question, top_k: [CHUNK])

    async def fake_generate(question, chunks):
        return NO_ANSWER

    monkeypatch.setattr(rag, "generate_answer", fake_generate)

    response = asyncio.run(answer_question("unrelated"))

    assert response.answer == NO_ANSWER
    assert response.sources == []


def test_off_topic_question_skips_the_llm(monkeypatch):
    monkeypatch.setattr(rag, "retrieve", lambda question, top_k: [])

    async def must_not_be_called(question, chunks):
        raise AssertionError("LLM should not be called when nothing was retrieved")

    monkeypatch.setattr(rag, "generate_answer", must_not_be_called)

    response = asyncio.run(answer_question("who won the world cup"))

    assert response.answer == NO_ANSWER
    assert response.sources == []


def test_real_answer_returns_the_sources_used(monkeypatch):
    monkeypatch.setattr(rag, "retrieve", lambda question, top_k: [CHUNK])

    async def fake_generate(question, chunks):
        return "Under 800 ms."

    monkeypatch.setattr(rag, "generate_answer", fake_generate)

    response = asyncio.run(answer_question("how fast?"))

    assert response.answer == "Under 800 ms."
    assert len(response.sources) == 1
    assert response.sources[0].source == "bank.pdf"
    assert response.sources[0].page == 7


def test_long_snippets_are_truncated(monkeypatch):
    long_chunk = RetrievedChunk(text="x" * 1000, source="a.txt", page=None, distance=0.4)
    monkeypatch.setattr(rag, "retrieve", lambda question, top_k: [long_chunk])

    async def fake_generate(question, chunks):
        return "ok"

    monkeypatch.setattr(rag, "generate_answer", fake_generate)

    response = asyncio.run(answer_question("q"))

    assert len(response.sources[0].snippet) <= rag.get_settings().max_snippet_chars + 1
