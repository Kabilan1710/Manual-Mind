from __future__ import annotations

from collections.abc import AsyncIterator

from app.domains.chat.orchestration.conversational_response_orchestrator import (
    ConversationalResponseOrchestrator,
)
from app.domains.interactions.streaming.response_event_dispatcher import ResponseEventDispatcher
from app.domains.interactions.streaming.streaming_formatter import StreamingFormatter
from app.domains.interactions.streaming.token_stream_orchestrator import TokenStreamOrchestrator
from app.shared.schemas.streaming_event_models import StreamingEvent


class StreamingResponseManager:
    def __init__(
        self,
        orchestrator: ConversationalResponseOrchestrator,
        dispatcher: ResponseEventDispatcher | None = None,
        token_streamer: TokenStreamOrchestrator | None = None,
        formatter: StreamingFormatter | None = None,
    ) -> None:
        self.orchestrator = orchestrator
        self.dispatcher = dispatcher or ResponseEventDispatcher()
        self.token_streamer = token_streamer or TokenStreamOrchestrator()
        self.formatter = formatter or StreamingFormatter()

    async def stream_chat(
        self,
        *,
        question: str,
        top_k: int,
        session_id: str | None = None,
        user_id: int | None = None,
        device_name: str | None = None,
        device_type: str | None = None,
    ) -> AsyncIterator[str]:
        result = await self.orchestrator.respond(
            question=question,
            top_k=top_k,
            session_id=session_id,
            user_id=user_id,
            device_name=device_name,
            device_type=device_type,
        )
        seq = 1
        started = StreamingEvent(event="response_started", session_id=result.session_id, sequence=seq, payload={"intent": result.intent})
        yield self.formatter.format_sse(started)
        await self.dispatcher.emit("response_started", result.session_id, {"intent": result.intent})

        seq += 1
        retrieval_event = StreamingEvent(
            event="retrieval_completed",
            session_id=result.session_id,
            sequence=seq,
            payload={"chunk_count": len(result.source_chunks)},
        )
        yield self.formatter.format_sse(retrieval_event)

        seq += 1
        citations_event = StreamingEvent(
            event="citations_generated",
            session_id=result.session_id,
            sequence=seq,
            payload={"citations": result.citations},
        )
        yield self.formatter.format_sse(citations_event)

        async for token in self.token_streamer.stream_text(result.formatted_response):
            seq += 1
            yield self.formatter.format_sse(
                StreamingEvent(
                    event="token",
                    session_id=result.session_id,
                    sequence=seq,
                    payload={"text": token},
                )
            )

        seq += 1
        confidence_event = StreamingEvent(
            event="confidence_updated",
            session_id=result.session_id,
            sequence=seq,
            payload={"confidence": result.confidence},
        )
        yield self.formatter.format_sse(confidence_event)

        if result.warnings:
            seq += 1
            yield self.formatter.format_sse(
                StreamingEvent(
                    event="hallucination_warning",
                    session_id=result.session_id,
                    sequence=seq,
                    payload={"warnings": result.warnings},
                )
            )

        if result.troubleshooting.get("active"):
            seq += 1
            yield self.formatter.format_sse(
                StreamingEvent(
                    event="troubleshooting_progress",
                    session_id=result.session_id,
                    sequence=seq,
                    payload=result.troubleshooting,
                )
            )

        seq += 1
        yield self.formatter.format_sse(
            StreamingEvent(
                event="response_completed",
                session_id=result.session_id,
                sequence=seq,
                payload={"confidence": result.confidence, "citations": result.citations},
            )
        )

