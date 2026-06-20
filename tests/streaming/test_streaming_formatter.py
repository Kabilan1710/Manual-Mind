from app.domains.interactions.streaming.streaming_formatter import StreamingFormatter
from app.shared.schemas.streaming_event_models import StreamingEvent


def test_streaming_formatter_outputs_sse_payload():
    event = StreamingEvent(event="token", session_id="s1", sequence=1, payload={"text": "hello"})
    payload = StreamingFormatter().format_sse(event)
    assert "event: token" in payload
    assert '"text": "hello"' in payload

