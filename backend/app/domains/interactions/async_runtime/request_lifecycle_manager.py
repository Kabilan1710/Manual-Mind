from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone


@dataclass(frozen=True)
class RequestLifecycle:
    interaction_id: str
    started_at: datetime
    status: str


class RequestLifecycleManager:
    def start(self, interaction_id: str) -> RequestLifecycle:
        return RequestLifecycle(interaction_id=interaction_id, started_at=datetime.now(timezone.utc), status="started")

