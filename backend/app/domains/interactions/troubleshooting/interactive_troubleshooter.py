from __future__ import annotations

from app.domains.interactions.troubleshooting.clarification_engine import ClarificationEngine
from app.domains.interactions.troubleshooting.live_diagnostic_session import LiveDiagnosticSession
from app.domains.interactions.troubleshooting.workflow_progress_tracker import WorkflowProgressTracker


class InteractiveTroubleshooter:
    def __init__(
        self,
        clarification_engine: ClarificationEngine | None = None,
        progress_tracker: WorkflowProgressTracker | None = None,
    ) -> None:
        self.clarification_engine = clarification_engine or ClarificationEngine()
        self.progress_tracker = progress_tracker or WorkflowProgressTracker()

    def start(self, session_id: str, troubleshooting: dict) -> LiveDiagnosticSession:
        return LiveDiagnosticSession(
            session_id=session_id,
            status="active" if troubleshooting.get("active") else "idle",
            progress=self.progress_tracker.snapshot(troubleshooting),
        )

