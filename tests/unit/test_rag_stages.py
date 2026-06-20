import pytest

from app.domains.rag.stages import ContextAssemblyStage, QueryUnderstandingStage, RerankingStage
from app.domains.vectorstore.schemas import VectorSearchResult


@pytest.mark.anyio
async def test_query_stage_strips_input():
    assert await QueryUnderstandingStage().run("  reset device  ") == "reset device"


@pytest.mark.anyio
async def test_reranking_orders_lowest_distance_first():
    chunks = [
        VectorSearchResult(text="later", score=0.9),
        VectorSearchResult(text="first", score=0.1),
    ]
    result = await RerankingStage().run(chunks)
    assert [chunk.text for chunk in result] == ["first", "later"]


@pytest.mark.anyio
async def test_context_assembly_handles_empty_chunks():
    assert "No retrieved" in await ContextAssemblyStage().run([])

