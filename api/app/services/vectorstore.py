"""Shared access to the embedding model and the Chroma collection.

Both calls are synchronous and CPU/IO heavy: callers in async code must run
them in a threadpool.
"""

from functools import lru_cache
from typing import TYPE_CHECKING

import chromadb
from chromadb.api.models.Collection import Collection
from chromadb.config import Settings as ChromaSettings

from app.core.config import get_settings

if TYPE_CHECKING:
    from sentence_transformers import SentenceTransformer


@lru_cache
def get_embedder() -> "SentenceTransformer":
    # Imported here because it pulls in torch (seconds of import time); the app
    # loads it once at startup via warm_up(), and tests never need it.
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(get_settings().embedding_model)


@lru_cache
def get_collection() -> Collection:
    settings = get_settings()
    client = chromadb.PersistentClient(
        path=str(settings.chroma_path),
        settings=ChromaSettings(anonymized_telemetry=False),
    )
    return client.get_or_create_collection(
        name=settings.collection_name,
        metadata={"hnsw:space": "cosine"},
    )


def embed_texts(texts: list[str]) -> list[list[float]]:
    vectors = get_embedder().encode(
        texts, normalize_embeddings=True, show_progress_bar=False
    )
    return vectors.tolist()


def warm_up() -> None:
    """Load the model and open the store at startup, not on the first request."""
    get_embedder()
    get_collection()
