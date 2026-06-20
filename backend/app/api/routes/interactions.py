from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from app.api.dependencies import (
    get_async_interaction_manager,
    get_conversational_response_orchestrator,
    get_ingestion_job_manager,
    get_session_orchestrator,
)
from app.domains.chat.orchestration.conversational_response_orchestrator import ConversationalResponseOrchestrator
from app.domains.chat.schemas import ChatRequest
from app.domains.interactions.async_runtime.async_interaction_manager import AsyncInteractionManager
from app.domains.interactions.ingestion.ingestion_job_manager import IngestionJobManager
from app.domains.interactions.session.session_orchestrator import SessionOrchestrator
from app.shared.schemas.api_response_models import APIResponse, AsyncAcceptedResponse


router = APIRouter(prefix="/api/v1", tags=["interactions"])


@router.post("/sessions/{session_id}")
async def create_session(
    session_id: str,
    user_id: int | None = None,
    device_name: str | None = None,
    device_type: str | None = None,
    orchestrator: SessionOrchestrator = Depends(get_session_orchestrator),
) -> APIResponse[dict]:
    context = orchestrator.start(
        session_id=session_id,
        user_id=user_id,
        device_name=device_name,
        device_type=device_type,
    )
    return APIResponse(data={"session_id": context.session_id, "connection_id": context.connection_id})


@router.post("/chat")
async def async_chat(
    payload: ChatRequest,
    async_manager: AsyncInteractionManager = Depends(get_async_interaction_manager),
    orchestrator: ConversationalResponseOrchestrator = Depends(get_conversational_response_orchestrator),
) -> APIResponse[dict]:
    interaction_id, lifecycle, result = await async_manager.execute(
        orchestrator.respond(
            question=payload.question,
            top_k=payload.top_k,
            session_id=payload.session_id,
            user_id=payload.user_id,
            device_name=payload.device_name,
            device_type=payload.device_type,
        )
    )
    return APIResponse(
        data={
            "interaction_id": interaction_id,
            "status": lifecycle.status,
            "session_id": result.session_id,
            "intent": result.intent,
            "response": result.formatted_response,
            "citations": result.citations,
            "confidence": result.confidence,
            "warnings": result.warnings,
        }
    )


@router.post("/ingestion/jobs")
async def create_ingestion_job(
    payload: dict,
    manager: IngestionJobManager = Depends(get_ingestion_job_manager),
) -> AsyncAcceptedResponse:
    job = manager.create_job(payload)
    manager.update(job["job_id"], status="queued", progress=5, details={"stage": "accepted"})
    return AsyncAcceptedResponse(job_id=job["job_id"], status="queued", message="Ingestion job accepted.")


@router.get("/ingestion/jobs/{job_id}")
async def get_ingestion_job(
    job_id: str,
    manager: IngestionJobManager = Depends(get_ingestion_job_manager),
) -> APIResponse[dict]:
    job = manager.get(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="Job not found.")
    return APIResponse(data=job)

