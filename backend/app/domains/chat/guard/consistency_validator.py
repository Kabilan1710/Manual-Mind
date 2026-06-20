from __future__ import annotations


class ConsistencyValidator:
    def validate(self, answer: str, context: str) -> list[str]:
        warnings = []
        if "replace" in answer.lower() and "replace" not in context.lower():
            warnings.append("Replacement action not explicitly grounded in retrieved context.")
        return warnings

