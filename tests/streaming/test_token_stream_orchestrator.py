import pytest

from app.domains.interactions.streaming.token_stream_orchestrator import TokenStreamOrchestrator


@pytest.mark.anyio
async def test_token_stream_orchestrator_chunks_text():
    chunks = []
    async for item in TokenStreamOrchestrator().stream_text("abcdefghij", chunk_size=3):
        chunks.append(item)
    assert chunks == ["abc", "def", "ghi", "j"]

