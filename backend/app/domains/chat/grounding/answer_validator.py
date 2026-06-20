from __future__ import annotations


class AnswerValidator:
    def validate(self, answer: str, citations: list[dict]) -> list[str]:
        warnings = []
        if not answer.strip():
            warnings.append("Empty answer generated.")
        if not citations:
            warnings.append("No source citations available for this answer.")
        if "I think" in answer or "probably" in answer.lower():
            warnings.append("Answer contains uncertain phrasing.")
        return warnings

