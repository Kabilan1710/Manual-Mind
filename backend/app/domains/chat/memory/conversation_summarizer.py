from __future__ import annotations

from app.models.chat import ChatHistory


class ConversationSummarizer:
    """Compact longer conversations into reusable technical memory."""

    def summarize(self, messages: list[ChatHistory], existing_summary: str | None = None) -> str:
        recent = []
        for message in messages[-4:]:
            recent.append(f"Q: {message.question.strip()}")
            recent.append(f"A: {message.response.strip()[:240]}")
        summary = " | ".join(recent)
        if existing_summary:
            summary = f"{existing_summary} | {summary}"
        return summary[:3500]

