from __future__ import annotations


class GroundednessEvaluator:
    def score(self, citation_count: int, warning_count: int) -> float:
        return round(max(min(citation_count / 4, 1.0) - (warning_count * 0.1), 0.0), 3)

