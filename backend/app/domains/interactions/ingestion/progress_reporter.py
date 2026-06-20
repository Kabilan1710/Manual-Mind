from __future__ import annotations


class ProgressReporter:
    def snapshot(self, status: str, progress: int, details: dict | None = None) -> dict:
        return {"status": status, "progress": progress, "details": details or {}}

