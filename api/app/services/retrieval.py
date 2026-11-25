"""Pipeline step 5: embed the question and fetch the top-k similar chunks."""

import logging
from dataclasses import dataclass

from app.core.config import get_settings
from app.services.vectorstore import embed_texts, get_collection

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class RetrievedChunk:
    text: str
    source: str
    page: int | None
    distance: float


def retrieve(question: str, top_k: int) -> list[RetrievedChunk]:
    """Synchronous: run in a threadpool from async code."""
    settings = get_settings()
    collection = get_collection()
    stored = collection.count()
    if stored == 0:
        return []

    result = collection.query(
        query_embeddings=embed_texts([question]),
        n_results=min(top_k, stored),
        include=["documents", "metadatas", "distances"],
    )
    documents = (result.get("documents") or [[]])[0]
    metadatas = (result.get("metadatas") or [[]])[0]
    distances = (result.get("distances") or [[]])[0]

    # Logged so max_distance can be tuned from real data
    logger.info(
        "retrieval question_chars=%d distances=%s max_distance=%.2f",
        len(question),
        [round(float(d), 3) for d in distances],
        settings.max_distance,
    )

    chunks: list[RetrievedChunk] = []
    for text, metadata, distance in zip(documents, metadatas, distances):
        if distance > settings.max_distance:
            continue
        page = metadata.get("page")
        chunks.append(
            RetrievedChunk(
                text=text,
                source=str(metadata.get("source", "unknown")),
                page=page if isinstance(page, int) else None,
                distance=float(distance),
            )
        )
    return chunks
