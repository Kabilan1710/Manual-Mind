from __future__ import annotations

from app.domains.interactions.optimization.streaming_buffer_manager import StreamingBufferManager


class InteractionOptimizer:
    def __init__(self, buffer_manager: StreamingBufferManager | None = None) -> None:
        self.buffer_manager = buffer_manager or StreamingBufferManager()

    def buffer_token(self, token: str) -> str | None:
        self.buffer_manager.append(token)
        if len(token) >= 24:
            return self.buffer_manager.flush()
        return None

