from __future__ import annotations


class GroundingConfidenceEngine:
    def score(self, citation_count: int, warning_count: int) -> float:
        base = min(citation_count / 4, 1.0)
        penalty = min(warning_count * 0.15, 0.6)
        return round(max(base - penalty, 0.0), 3)

