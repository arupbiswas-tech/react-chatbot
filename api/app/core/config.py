from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

API_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    """All tunables live here. Values can be overridden in api/.env."""

    model_config = SettingsConfigDict(
        env_file=API_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Secrets / external services (set in api/.env, never committed)
    groq_api_key: str = ""
    groq_model: str = ""

    # Embeddings (run locally; Groq has no embeddings endpoint)
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"

    # Vector store
    chroma_path: Path = API_ROOT / "chroma_data"
    collection_name: str = "documents"

    # Chunking
    chunk_size: int = 800
    chunk_overlap: int = 100

    # Retrieval
    top_k: int = 4
    # Cosine distance cut-off; chunks farther than this are treated as irrelevant.
    # Tuned on logged distances (all-MiniLM-L6-v2): useful chunks <= ~0.70,
    # off-topic questions >= ~0.84. Re-check if the embedding model or corpus changes.
    max_distance: float = 0.8

    # Generation
    llm_temperature: float = 0.1
    max_snippet_chars: int = 240

    # Uploads
    max_upload_mb: int = 10

    # HTTP
    cors_origins: list[str] = ["http://localhost:5173"]


@lru_cache
def get_settings() -> Settings:
    return Settings()
