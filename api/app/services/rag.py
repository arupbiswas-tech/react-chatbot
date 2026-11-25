"""Orchestrates retrieve -> generate -> respond for /chat (pipeline steps 5-7)."""

from fastapi.concurrency import run_in_threadpool

from app.core.config import get_settings
from app.schemas.chat import ChatResponse, SourceOut
from app.services.generation import NO_ANSWER, generate_answer
from app.services.retrieval import RetrievedChunk, retrieve


def _to_source(chunk: RetrievedChunk, max_chars: int) -> SourceOut:
    snippet = chunk.text if len(chunk.text) <= max_chars else chunk.text[:max_chars].rstrip() + "…"
    return SourceOut(source=chunk.source, page=chunk.page, snippet=snippet)


def _is_no_answer(answer: str) -> bool:
    normalized = answer.strip().rstrip(".").lower()
    return normalized.startswith(NO_ANSWER.rstrip(".").lower())


async def answer_question(question: str, top_k: int | None = None) -> ChatResponse:
    settings = get_settings()
    chunks = await run_in_threadpool(retrieve, question, top_k or settings.top_k)

    # Nothing relevant retrieved: skip the LLM call entirely.
    if not chunks:
        return ChatResponse(answer=NO_ANSWER, sources=[])

    answer = await generate_answer(question, chunks)

    # The model declined to answer, so it used none of the passages: cite nothing.
    if _is_no_answer(answer):
        return ChatResponse(answer=NO_ANSWER, sources=[])

    return ChatResponse(
        answer=answer,
        sources=[_to_source(chunk, settings.max_snippet_chars) for chunk in chunks],
    )
