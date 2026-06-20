from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from html import escape

from app.api.dependencies import get_chat_repository, get_conversation_session_repository
from app.domains.chat.repository import ChatHistoryRepository
from app.domains.chat.conversation_repository import ConversationSessionRepository


router = APIRouter(prefix="/admin/chat", tags=["admin"])


@router.get("/sessions")
async def admin_list_sessions(
    chat_repository: ChatHistoryRepository = Depends(get_chat_repository),
    session_repository: ConversationSessionRepository = Depends(get_conversation_session_repository),
):
    sessions = session_repository.list_recent()
    messages = chat_repository.list_session_messages()
    messages_by_session: dict[str, list] = {}
    for message in messages:
        if message.session_id:
            messages_by_session.setdefault(message.session_id, []).append(message)

    rows = []
    for s in sessions:
        msgs = messages_by_session.get(s.session_id, [])
        title = escape((msgs[0].question if msgs else s.session_id)[:70]) if msgs else escape(s.session_id)
        rows.append(f'<tr><td>{escape(s.session_id)}</td><td>{title}</td><td>{len(msgs)}</td><td><a href="/admin/chat/{escape(s.session_id)}">View</a></td></tr>')

    html = f"""
    <html>
      <head><title>Chat Sessions</title></head>
      <body>
        <h1>Chat Sessions</h1>
        <table border="1" cellpadding="6">
          <tr><th>Session ID</th><th>Title</th><th>Messages</th><th>Action</th></tr>
          {''.join(rows)}
        </table>
      </body>
    </html>
    """
    return HTMLResponse(html)


from fastapi.responses import HTMLResponse


@router.get("/{session_id}")
async def admin_view_session(
    session_id: str,
    chat_repository: ChatHistoryRepository = Depends(get_chat_repository),
):
    messages = chat_repository.by_session(session_id)
    if messages is None:
        raise HTTPException(status_code=404, detail="Session not found")

    msgs_html = []
    for m in sorted(messages, key=lambda it: it.timestamp):
        q = escape(m.question or "")
        r = escape(m.response or "")
        ts = escape(str(m.timestamp))
        msgs_html.append(f'<div style="margin-bottom:12px"><b>{ts}</b><div><i>Q:</i> {q}</div><div><i>A:</i> {r}</div></div>')

    # Link to open in frontend (assumes frontend supports session_id query param)
    continue_link = f"/?session_id={escape(session_id)}"

    html = f"""
    <html>
      <head><title>Session {escape(session_id)}</title></head>
      <body>
        <h1>Session {escape(session_id)}</h1>
        <p><a href="{continue_link}">Continue in app</a></p>
        {''.join(msgs_html)}
      </body>
    </html>
    """
    return HTMLResponse(html)
