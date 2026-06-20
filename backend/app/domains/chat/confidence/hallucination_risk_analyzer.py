from __future__ import annotations


class HallucinationRiskAnalyzer:
    def score(self, answer: str, citation_count: int, retrieval_score: float) -> float:
        uncertainty = 0.25 if any(token in answer.lower() for token in ("guess", "maybe", "probably")) else 0.0
        coverage_penalty = 0.35 if citation_count == 0 else max(0.0, 0.25 - (citation_count * 0.05))
        retrieval_penalty = max(0.0, 0.4 - retrieval_score)
        return round(min(uncertainty + coverage_penalty + retrieval_penalty, 1.0), 3)

