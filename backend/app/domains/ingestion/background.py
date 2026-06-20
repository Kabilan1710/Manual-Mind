from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from fastapi import BackgroundTasks

from app.infrastructure.logging import get_logger


logger = get_logger("ingestion.background")


@dataclass(frozen=True)
class BackgroundJob:
    name: str
    payload: dict[str, Any]


class BackgroundTaskDispatcher:
    """Background execution boundary designed to be swapped for Celery/RQ later."""

    def __init__(self, background_tasks: BackgroundTasks | None = None) -> None:
        self.background_tasks = background_tasks

    def dispatch(self, job: BackgroundJob, callable_, *args: Any, **kwargs: Any) -> None:
        logger.info("background_job_scheduled", job_name=job.name, payload=job.payload)
        if self.background_tasks is not None:
            self.background_tasks.add_task(callable_, *args, **kwargs)

