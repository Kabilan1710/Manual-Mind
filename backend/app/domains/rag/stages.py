from __future__ import annotations

from app.domains.vectorstore.schemas import VectorSearchResult
from app.infrastructure.config import Settings, settings


class QueryUnderstandingStage:
    async def run(self, question: str) -> str:
        return question.strip()


class RerankingStage:
    async def run(self, chunks: list[VectorSearchResult]) -> list[VectorSearchResult]:
        return sorted(chunks, key=lambda item: item.score)


class ContextAssemblyStage:
    def __init__(self, config: Settings = settings) -> None:
        self.config = config

    async def run(self, chunks: list[VectorSearchResult]) -> str:
        selected = chunks[: self.config.max_context_chunks]
        blocks = []
        for index, chunk in enumerate(selected, start=1):
            blocks.append(f"[Chunk {index} | score={chunk.score:.4f}]\n{chunk.text}")
        return "\n\n".join(blocks) or "No retrieved manual context is available."


class PromptBuilderStage:
    def __init__(self, config: Settings = settings) -> None:
        self.config = config

    async def run(self, question: str, context: str) -> str:
        prompt = (
            "You are an enterprise device manual assistant. Answer strictly from the "
            "provided manual context. If the context is insufficient, state that the "
            "available manual content does not contain enough information.\n\n"
            f"Manual context:\n{context}\n\nQuestion:\n{question}\n\nAnswer:"
        )
        return prompt[: self.config.max_prompt_chars]


class ResponseFormattingStage:
    async def run(self, response: str) -> str:
        return response.strip()

