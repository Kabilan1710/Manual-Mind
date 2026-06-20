import pytest

from app.domains.rag.service import RAGPipelineService
from app.domains.retrieval.pipeline import RetrievalPipeline
from app.domains.vectorstore.schemas import VectorSearchResult


class MockEmbeddingProvider:
    async def embed_text(self, text: str):
        return [0.1, 0.2]

    async def embed_batch(self, texts: list[str]):
        return [[0.1, 0.2] for _ in texts]


class MockVectorProvider:
    async def add_vectors(self, vectors, texts, metadatas):
        return [0]

    async def search(self, query_vector, top_k):
        return [VectorSearchResult(text="Press power for 3 seconds.", score=0.05)]

    async def health_check(self):
        return True


class MockLLMProvider:
    async def generate(self, prompt: str, system_prompt: str | None = None):
        return "Press power for 3 seconds."


@pytest.mark.anyio
async def test_rag_pipeline_with_mock_providers():
    retrieval = RetrievalPipeline(MockEmbeddingProvider(), MockVectorProvider())
    service = RAGPipelineService(retrieval, MockLLMProvider())
    result = await service.answer("How do I turn it on?", top_k=3)
    assert result.response == "Press power for 3 seconds."
    assert len(result.source_chunks) == 1

