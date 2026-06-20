from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any

@dataclass
class RAGResult:
    response: str
    source_chunks: list = field(default_factory=list)

class RAGPipelineService:
    """Domain-facing RAG service. Wraps RetrievalPipeline + LLMProvider."""
    def __init__(self, retrieval_pipeline, llm_provider) -> None:
        self.retrieval = retrieval_pipeline
        self.llm = llm_provider

    async def answer(self, question: str, top_k: int = 5) -> RAGResult:
        result = await self.retrieval.retrieve(query=question, top_k=top_k)
        context = "\n\n".join(c.text for c in result.chunks)
        prompt = f"Answer based on the manual content:\n\n{context}\n\nQuestion: {question}"
        response = await self.llm.generate(prompt)
        return RAGResult(response=response, source_chunks=result.chunks)
