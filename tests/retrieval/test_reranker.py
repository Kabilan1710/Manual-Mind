from app.domains.retrieval.reranker import Reranker
from app.domains.vectorstore.schemas import VectorSearchResult


def test_reranker_boosts_error_sections_for_error_queries():
    results = [
        VectorSearchResult("general usage", 0.01, {"content_type": "general", "content_priority": 50}),
        VectorSearchResult("E-10 cause solution", 0.2, {"content_type": "error_code", "content_priority": 95}),
    ]
    ranked = Reranker().rerank("error E-10", results)
    assert ranked[0].metadata["content_type"] == "error_code"

