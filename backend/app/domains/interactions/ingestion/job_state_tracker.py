from __future__ import annotations

from datetime import datetime, timezone


class JobStateTracker:
    def __init__(self) -> None:
        self._jobs: dict[str, dict] = {}

    def create(self, job_id: str, payload: dict) -> dict:
        job = {"job_id": job_id, "status": "queued", "progress": 0, "payload": payload, "updated_at": datetime.now(timezone.utc)}
        self._jobs[job_id] = job
        return job

    def update(self, job_id: str, **updates) -> dict:
        job = self._jobs[job_id]
        job.update(updates)
        job["updated_at"] = datetime.now(timezone.utc)
        return job

    def get(self, job_id: str) -> dict | None:
        return self._jobs.get(job_id)

