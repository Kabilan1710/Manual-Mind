from app.domains.chat.confidence.confidence_scorer import ConfidenceScorer
from app.domains.vectorstore.schemas import VectorSearchResult


def test_confidence_scoring_flags_low_grounding():
    chunks = [VectorSearchResult("General info", 0.2, {"retrieval_score": 0.2})]
    scores = ConfidenceScorer().score("Probably replace the board", [], chunks, ["No source citations available for this answer."])
    assert scores["needs_clarification"] is True

