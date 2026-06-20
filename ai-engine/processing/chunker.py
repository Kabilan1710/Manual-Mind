from __future__ import annotations

from typing import Any, Dict, Iterable, List


try:
    from langchain_text_splitters import RecursiveCharacterTextSplitter
except ImportError:  # pragma: no cover - compatibility fallback
    from langchain.text_splitter import RecursiveCharacterTextSplitter


class TextChunker:
    def __init__(
        self,
        chunk_size: int = 1000,
        chunk_overlap: int = 150,
        separators: list[str] | None = None,
    ) -> None:
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=separators or ["\n\n", "\n", ". ", " ", ""],
        )

    def chunk_text(self, text: str, metadata: Dict[str, Any] | None = None) -> List[Dict[str, Any]]:
        if not text.strip():
            return []
        docs = self.splitter.create_documents([text], metadatas=[metadata or {}])
        chunks: List[Dict[str, Any]] = []
        for index, doc in enumerate(docs):
            chunk_metadata = dict(doc.metadata)
            chunk_metadata["chunk_index"] = index
            chunks.append({"text": doc.page_content, "metadata": chunk_metadata})
        return chunks

    def chunk_pages(
        self,
        pages: Iterable[Dict[str, Any]],
        base_metadata: Dict[str, Any] | None = None,
    ) -> List[Dict[str, Any]]:
        chunks: List[Dict[str, Any]] = []
        for page in pages:
            metadata = {**(base_metadata or {}), **page.get("metadata", {})}
            page_chunks = self.chunk_text(page.get("text", ""), metadata=metadata)
            chunks.extend(page_chunks)
        for index, chunk in enumerate(chunks):
            chunk["metadata"]["global_chunk_index"] = index
        return chunks

