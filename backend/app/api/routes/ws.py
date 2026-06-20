from __future__ import annotations

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.domains.interactions.troubleshooting.interactive_troubleshooter import InteractiveTroubleshooter
from app.domains.interactions.websocket.websocket_manager import WebSocketManager
from app.shared.schemas.streaming_event_models import StreamingEvent


router = APIRouter(tags=["websocket"])

_websocket_manager = WebSocketManager()
_interactive_troubleshooter = InteractiveTroubleshooter()


@router.websocket("/ws/chat/{session_id}")
async def websocket_chat(session_id: str, websocket: WebSocket) -> None:
    connection_id = await _websocket_manager.connect(session_id, websocket)
    try:
        await _websocket_manager.send_event(
            session_id,
            StreamingEvent(event="response_started", session_id=session_id, sequence=1, payload={"status": "connected"}),
        )
        while True:
            payload = await websocket.receive_json()
            await _websocket_manager.send_event(
                session_id,
                StreamingEvent(event="token", session_id=session_id, sequence=2, payload={"echo": payload}),
            )
    except WebSocketDisconnect:
        _websocket_manager.disconnect(session_id, connection_id)


@router.websocket("/ws/troubleshooting/{session_id}")
async def websocket_troubleshooting(session_id: str, websocket: WebSocket) -> None:
    connection_id = await _websocket_manager.connect(session_id, websocket)
    try:
        session = _interactive_troubleshooter.start(session_id, {"active": True, "problem_type": "general_fault"})
        await _websocket_manager.send_event(
            session_id,
            StreamingEvent(
                event="troubleshooting_progress",
                session_id=session_id,
                sequence=1,
                payload={"status": session.status, "progress": session.progress},
            ),
        )
        while True:
            payload = await websocket.receive_json()
            await _websocket_manager.send_event(
                session_id,
                StreamingEvent(event="token", session_id=session_id, sequence=2, payload={"echo": payload}),
            )
    except WebSocketDisconnect:
        _websocket_manager.disconnect(session_id, connection_id)


@router.websocket("/ws/ingestion/{job_id}")
async def websocket_ingestion(job_id: str, websocket: WebSocket) -> None:
    connection_id = await _websocket_manager.connect(job_id, websocket)
    try:
        await _websocket_manager.send_event(
            job_id,
            StreamingEvent(event="response_started", session_id=job_id, sequence=1, payload={"job_id": job_id}),
        )
        while True:
            payload = await websocket.receive_text()
            await _websocket_manager.send_event(
                job_id,
                StreamingEvent(event="token", session_id=job_id, sequence=2, payload={"echo": payload}),
            )
    except WebSocketDisconnect:
        _websocket_manager.disconnect(job_id, connection_id)

