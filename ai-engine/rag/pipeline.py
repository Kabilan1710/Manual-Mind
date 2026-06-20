from __future__ import annotations

import inspect
from typing import Any, Dict

from rag.prompt_builder import PromptBuilder


class RAGPipeline:
    def __init__(
        self,
        retriever: Any,
        llm_client: Any,
        prompt_builder: PromptBuilder | None = None,
    ) -> None:
        self.retriever = retriever
        self.llm_client = llm_client
        self.prompt_builder = prompt_builder or PromptBuilder()

    async def run(self, question: str, top_k: int = 5) -> Dict[str, Any]:
        chunks = self.retriever.retrieve(question=question, top_k=top_k)
        prompt = self.prompt_builder.build(question=question, chunks=chunks)
        response = self.llm_client.generate(prompt)
        if inspect.isawaitable(response):
            response = await response
        return {
            "question": question,
            "response": response,
            "source_chunks": chunks,
        }

