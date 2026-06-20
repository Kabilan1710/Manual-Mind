from __future__ import annotations

from typing import Iterable, Protocol


class RetrievedChunk(Protocol):
    text: str
    score: float


class PromptBuilder:
    def build(self, question: str, chunks: Iterable[RetrievedChunk]) -> str:
        context = self._format_context(chunks)
        return (
            "You are an enterprise device manual assistant. Answer strictly from the "
            "provided manual context. If the context is insufficient, say that the "
            "manual content currently available does not contain enough information.\n\n"
            f"Manual context:\n{context}\n\n"
            f"Question:\n{question}\n\n"
            "Answer:"
        )

    def _format_context(self, chunks: Iterable[RetrievedChunk]) -> str:
        blocks = []
        for index, chunk in enumerate(chunks, start=1):
            blocks.append(f"[Chunk {index} | score={chunk.score:.4f}]\n{chunk.text}")
        if not blocks:
            return "No retrieved manual context is available."
        return "\n\n".join(blocks)

