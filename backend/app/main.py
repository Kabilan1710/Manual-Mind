from __future__ import annotations

import asyncio
from contextlib import asynccontextmanager
from collections.abc import AsyncIterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path

from app.api.routes import chat, health, interactions, manuals, streaming, upload, ws
from app.api.routes import admin_chat
from app.auth.routes import router as auth_router
from app.infrastructure.config import settings
from app.infrastructure.database import init_db
from app.infrastructure.logging import configure_logging, get_logger
from app.shared.middleware.exception_handlers import register_exception_handlers
from app.shared.middleware.rate_limit import RateLimitPreparationMiddleware
from app.shared.middleware.request_context import RequestContextMiddleware


configure_logging(settings.environment)
logger = get_logger("main")


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings.ensure_directories()
    if settings.auto_create_tables:
        logger.info("database_initialization_started")
        await asyncio.to_thread(init_db)
        logger.info("database_initialization_completed")
    yield


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description="AI-powered device manual assistant with RAG pipeline",
        debug=settings.debug,
        lifespan=lifespan,
    )
    app.add_middleware(
        RateLimitPreparationMiddleware,
        enabled=settings.rate_limit_enabled,
        requests_per_minute=settings.rate_limit_requests_per_minute,
    )
    app.add_middleware(RequestContextMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    # Auth routes
    app.include_router(auth_router)
    # API routes
    app.include_router(health.router)
    app.include_router(upload.router)
    app.include_router(manuals.router)
    app.include_router(chat.router)
    app.include_router(interactions.router)
    app.include_router(streaming.router)
    app.include_router(ws.router)
    app.include_router(admin_chat.router)
    register_exception_handlers(app)

    # Serve frontend static files
    static_dir = Path(__file__).parent.parent.parent / "frontend" / "dist"
    if static_dir.exists():
        app.mount("/", StaticFiles(directory=str(static_dir), html=True), name="static")

    return app


app = create_app()
