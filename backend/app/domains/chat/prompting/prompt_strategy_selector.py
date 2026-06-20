from __future__ import annotations


class PromptStrategySelector:
    def select(self, intent: str, troubleshooting_active: bool, low_confidence: bool) -> str:
        if low_confidence:
            return "clarify"
        if troubleshooting_active:
            return "troubleshooting"
        if intent == "specification_lookup":
            return "specification"
        return "general"

