from __future__ import annotations

import json

from app.shared.schemas.streaming_event_models import StreamingEvent


class StreamingFormatter:
    def format_sse(self, event: StreamingEvent) -> str:
        payload = event.model_dump(mode="json")
        return f"event: {event.event}\ndata: {json.dumps(payload)}\n\n"

