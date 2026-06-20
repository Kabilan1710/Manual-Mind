from __future__ import annotations


class ConversationStateManager:
    def merge(self, existing: dict | None, updates: dict | None) -> dict:
        state = dict(existing or {})
        state.update(updates or {})
        return state

