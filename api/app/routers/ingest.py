from pathlib import Path

from fastapi import APIRouter, File, HTTPException, UploadFile, status
from fastapi.concurrency import run_in_threadpool

from app.core.config import get_settings
from app.schemas.ingest import IngestResponse
from app.services.ingestion import SUPPORTED_EXTENSIONS, IngestionError, ingest_document

router = APIRouter()


@router.post("/ingest", response_model=IngestResponse)
async def ingest(file: UploadFile = File(...)) -> IngestResponse:
    settings = get_settings()
    filename = file.filename or ""

    if Path(filename).suffix.lower() not in SUPPORTED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail="Only .pdf and .txt files are supported.",
        )

    data = await file.read()
    if len(data) > settings.max_upload_mb * 1024 * 1024:
        raise HTTPException(
            status_code=413,
            detail=f"File exceeds the {settings.max_upload_mb} MB limit.",
        )

    try:
        result = await run_in_threadpool(ingest_document, filename, data)
    except IngestionError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    return IngestResponse(document_id=result.document_id, chunks=result.chunks)
