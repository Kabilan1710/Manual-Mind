from __future__ import annotations


class ChunkQualityEvaluator:
    """Score semantic completeness and retrieval usefulness of chunks."""

    def score(self, text: str) -> float:
        stripped = text.strip()
        if not stripped:
            return 0.0
        length_score = min(len(stripped) / 700, 1.0)
        sentence_score = min(stripped.count(".") / 3, 1.0)
        continuity_score = 1.0 if any(token in stripped.lower() for token in ("step", "warning", "error", "solution")) else 0.6
        return round((length_score * 0.45) + (sentence_score * 0.25) + (continuity_score * 0.30), 3)

