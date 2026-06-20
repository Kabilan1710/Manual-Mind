from __future__ import annotations


class ConversationEvaluator:
    def continuity_score(self, session_summary: str, answer: str) -> float:
        if not session_summary:
            return 0.5
        overlap = len(set(session_summary.lower().split()) & set(answer.lower().split()))
        return round(min(overlap / 10, 1.0), 3)

