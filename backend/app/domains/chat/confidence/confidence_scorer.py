from __future__ import annotations

from app.domains.chat.confidence.grounding_confidence_engine import GroundingConfidenceEngine
from app.domains.chat.confidence.hallucination_risk_analyzer import HallucinationRiskAnalyzer
from app.domains.vectorstore.schemas import VectorSearchResult


class ConfidenceScorer:
    def __init__(
        self,
        grounding_engine: GroundingConfidenceEngine | None = None,
        risk_analyzer: HallucinationRiskAnalyzer | None = None,
    ) -> None:
        self.grounding_engine = grounding_engine or GroundingConfidenceEngine()
        self.risk_analyzer = risk_analyzer or HallucinationRiskAnalyzer()

    def score(
        self,
        answer: str,
        citations: list[dict],
        chunks: list[VectorSearchResult],
        warnings: list[str],
    ) -> dict[str, float | str | bool]:
        avg_retrieval = 0.0
        if chunks:
            avg_retrieval = sum(float(chunk.metadata.get("retrieval_score", 0.0)) for chunk in chunks) / len(chunks)
        grounding = self.grounding_engine.score(len(citations), len(warnings))
        hallucination_risk = self.risk_analyzer.score(answer, len(citations), avg_retrieval)
        answer_confidence = round(max((avg_retrieval * 0.5) + (grounding * 0.5) - (hallucination_risk * 0.3), 0.0), 3)
        return {
            "retrieval_confidence": round(avg_retrieval, 3),
            "grounding_confidence": grounding,
            "answer_confidence": answer_confidence,
            "hallucination_risk": hallucination_risk,
            "needs_clarification": answer_confidence < 0.45 or hallucination_risk > 0.5,
        }

