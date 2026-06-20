from fastapi import APIRouter, Depends

from app.api.dependencies import get_system_health_service
from app.domains.system.service import SystemHealthService
from app.infrastructure.config import settings
from app.shared.schemas.health import HealthResponse, MetricsResponse


router = APIRouter(tags=["system"])


@router.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    return HealthResponse(status="running")


@router.get("/health/database", response_model=HealthResponse)
async def database_health(
    service: SystemHealthService = Depends(get_system_health_service),
) -> HealthResponse:
    return HealthResponse(**await service.database())


@router.get("/health/vectorstore", response_model=HealthResponse)
async def vectorstore_health(
    service: SystemHealthService = Depends(get_system_health_service),
) -> HealthResponse:
    return HealthResponse(**await service.vectorstore())


@router.get("/health/llm", response_model=HealthResponse)
async def llm_health(
    service: SystemHealthService = Depends(get_system_health_service),
) -> HealthResponse:
    return HealthResponse(**await service.llm())


@router.get("/metrics", response_model=MetricsResponse)
async def metrics() -> MetricsResponse:
    return MetricsResponse(
        service=settings.app_name,
        environment=settings.environment,
        metrics={
            "max_upload_mb": settings.max_upload_mb,
            "max_vector_results": settings.max_vector_results,
            "max_context_chunks": settings.max_context_chunks,
            "rate_limit_enabled": str(settings.rate_limit_enabled).lower(),
            "streaming_enabled": "true",
            "websocket_enabled": "true",
            "interaction_mode": "enterprise",
        },
    )
