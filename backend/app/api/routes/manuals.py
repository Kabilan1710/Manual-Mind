from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.dependencies import get_manual_service
from app.domains.manuals.schemas import ManualResponse
from app.domains.manuals.service import ManualService


router = APIRouter(prefix="/manuals", tags=["manuals"])


@router.get("", response_model=list[ManualResponse])
async def list_manuals(service: ManualService = Depends(get_manual_service)) -> list[ManualResponse]:
    return service.list_manuals()


@router.get("/{manual_id}", response_model=ManualResponse)
async def get_manual(
    manual_id: int,
    service: ManualService = Depends(get_manual_service),
) -> ManualResponse:
    return service.get_manual(manual_id)
