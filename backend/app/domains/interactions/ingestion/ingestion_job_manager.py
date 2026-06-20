from __future__ import annotations

from uuid import uuid4

from app.domains.interactions.ingestion.job_state_tracker import JobStateTracker
from app.domains.interactions.ingestion.progress_reporter import ProgressReporter


class IngestionJobManager:
    def __init__(
        self,
        tracker: JobStateTracker | None = None,
        reporter: ProgressReporter | None = None,
    ) -> None:
        self.tracker = tracker or JobStateTracker()
        self.reporter = reporter or ProgressReporter()

    def create_job(self, payload: dict) -> dict:
        job_id = uuid4().hex
        return self.tracker.create(job_id, payload)

    def update(self, job_id: str, status: str, progress: int, details: dict | None = None) -> dict:
        snapshot = self.reporter.snapshot(status, progress, details)
        return self.tracker.update(job_id, **snapshot)

    def get(self, job_id: str) -> dict | None:
        return self.tracker.get(job_id)

