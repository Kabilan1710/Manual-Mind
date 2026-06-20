import pytest

from app.domains.interactions.async_runtime.async_interaction_manager import AsyncInteractionManager


@pytest.mark.anyio
async def test_async_interaction_manager_executes_coroutine():
    manager = AsyncInteractionManager()
    interaction_id, lifecycle, result = await manager.execute(_sample())
    assert interaction_id
    assert lifecycle.status == "started"
    assert result == "ok"


async def _sample():
    return "ok"

