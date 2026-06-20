from __future__ import annotations

from fastapi import APIRouter, Depends, File, Form, UploadFile, status

from app.api.dependencies import get_ingestion_orchestrator
from app.domains.ingestion.orchestrator import IngestionOrchestrator
from app.domains.manuals.schemas import ManualUploadResponse
from app.infrastructure.logging import get_logger


router = APIRouter(prefix="/upload", tags=["upload"])
logger = get_logger("upload_route")


@router.post(
    "/manual",
    response_model=ManualUploadResponse,
    status_code=status.HTTP_201_CREATED,
)
async def upload_manual(
    file: UploadFile = File(...),
    device_name: str = Form(...),
    brand: str | None = Form(default=None),
    model: str | None = Form(default=None),
    ingestion: IngestionOrchestrator = Depends(get_ingestion_orchestrator),
) -> ManualUploadResponse:
    result = await ingestion.ingest_manual(
        file=file,
        device_name=device_name,
        brand=brand,
        model=model,
    )
    manual = ingestion.manual_service.get_manual(result.manual_id)
    logger.info("manual_uploaded", manual_id=manual.id, file_path=manual.file_path)
    return ManualUploadResponse(
        id=manual.id,
        device_name=manual.device_name,
        brand=manual.brand,
        model=manual.model,
        file_path=manual.file_path,
        filename=result.filename,
        indexed_chunk_count=result.indexed_chunk_count,
        uploaded_at=manual.uploaded_at,
    )
