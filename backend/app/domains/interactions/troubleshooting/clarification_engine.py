from __future__ import annotations


class ClarificationEngine:
    def next_question(self, troubleshooting: dict) -> str | None:
        return troubleshooting.get("clarifying_question")

