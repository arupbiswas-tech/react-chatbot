"""Pipeline steps 1-4: ingest -> chunk -> embed -> store."""

import re
from io import BytesIO
from pathlib import Path
from typing import NamedTuple
from uuid import uuid4

from pypdf import PdfReader
from pypdf.errors import PyPdfError

from app.core.config import get_settings
from app.services.vectorstore import embed_texts, get_collection

SUPPORTED_EXTENSIONS = {".pdf", ".txt"}
_ADD_BATCH_SIZE = 500


class IngestionError(ValueError):
    """The uploaded document can't be turned into chunks."""


class IngestResult(NamedTuple):
    document_id: str
    chunks: int


def extract_pages(filename: str, data: bytes) -> list[tuple[int | None, str]]:
    """Return (page_number, text) pairs. Page is None for formats without pages."""
    suffix = Path(filename).suffix.lower()

    if suffix == ".txt":
        return [(None, data.decode("utf-8", errors="replace"))]

    if suffix == ".pdf":
        try:
            reader = PdfReader(BytesIO(data))
            if reader.is_encrypted:
                raise IngestionError("Encrypted PDFs are not supported.")
            return [
                (number, page.extract_text() or "")
                for number, page in enumerate(reader.pages, start=1)
            ]
        except PyPdfError as exc:
            raise IngestionError("Could not read the PDF file.") from exc

    raise IngestionError(f"Unsupported file type: {suffix or 'unknown'}")


def clean_text(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def chunk_text(text: str, size: int, overlap: int) -> list[str]:
    """Split text into ~size-character chunks that overlap, preferring to cut on spaces."""
    if size <= overlap:
        raise ValueError("chunk_size must be larger than chunk_overlap")

    chunks: list[str] = []
    length = len(text)
    start = 0
    while start < length:
        end = min(start + size, length)
        if end < length:
            cut = text.rfind(" ", start + size // 2, end)
            if cut != -1:
                end = cut
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end >= length:
            break
        start = max(end - overlap, start + 1)
        # Don't begin the next chunk mid-word: move to the next word boundary
        # inside the overlap (if the overlap holds no space, keep the exact cut).
        if text[start - 1] != " ":
            boundary = text.find(" ", start, end)
            if boundary != -1:
                start = boundary + 1
    return chunks


def ingest_document(filename: str, data: bytes) -> IngestResult:
    """Synchronous and CPU-heavy: run in a threadpool from async code."""
    settings = get_settings()
    safe_name = Path(filename).name
    document_id = uuid4().hex

    texts: list[str] = []
    metadatas: list[dict[str, str | int]] = []
    for page, raw in extract_pages(safe_name, data):
        for chunk in chunk_text(
            clean_text(raw), settings.chunk_size, settings.chunk_overlap
        ):
            metadata: dict[str, str | int] = {
                "source": safe_name,
                "document_id": document_id,
                "chunk_index": len(texts),
            }
            if page is not None:
                metadata["page"] = page
            texts.append(chunk)
            metadatas.append(metadata)

    if not texts:
        raise IngestionError(
            "No extractable text found (scanned PDFs need OCR, which is not supported)."
        )

    collection = get_collection()
    for offset in range(0, len(texts), _ADD_BATCH_SIZE):
        batch_texts = texts[offset : offset + _ADD_BATCH_SIZE]
        collection.add(
            ids=[f"{document_id}-{offset + i}" for i in range(len(batch_texts))],
            documents=batch_texts,
            embeddings=embed_texts(batch_texts),
            metadatas=metadatas[offset : offset + _ADD_BATCH_SIZE],
        )

    return IngestResult(document_id=document_id, chunks=len(texts))
