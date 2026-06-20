from __future__ import annotations

from app.domains.chat.memory.session_context_manager import SessionContext


class MemoryRetriever:
    """Build retrieval-aware memory injection from recent and summarized conversation state."""

    def memory_prompt(self, context: SessionContext) -> str:
        lines = []
        if context.device_name or context.device_type:
            lines.append(f"Active device context: {context.device_name or 'unknown'} ({context.device_type or 'unspecified'})")
        if context.summary:
            lines.append(f"Conversation summary: {context.summary}")
        if context.short_term_memory:
            lines.append("Recent turns:")
            for turn in context.short_term_memory[-3:]:
                lines.append(f"User: {turn['question']}")
                lines.append(f"Assistant: {turn['response'][:220]}")
        if context.troubleshooting_state:
            lines.append(f"Troubleshooting state: {context.troubleshooting_state}")
        return "\n".join(lines).strip()

