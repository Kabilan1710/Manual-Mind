from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class LiveDiagnosticSession:
    session_id: str
    status: str
    progress: dict

