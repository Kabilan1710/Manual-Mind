from __future__ import annotations

from app.domains.interactions.async_runtime.interaction_scheduler import InteractionScheduler
from app.domains.interactions.async_runtime.request_lifecycle_manager import RequestLifecycleManager
from app.domains.interactions.async_runtime.task_coordinator import TaskCoordinator


class AsyncInteractionManager:
    def __init__(
        self,
        scheduler: InteractionScheduler | None = None,
        lifecycle_manager: RequestLifecycleManager | None = None,
        coordinator: TaskCoordinator | None = None,
    ) -> None:
        self.scheduler = scheduler or InteractionScheduler()
        self.lifecycle_manager = lifecycle_manager or RequestLifecycleManager()
        self.coordinator = coordinator or TaskCoordinator()

    async def execute(self, coroutine):
        interaction_id = self.scheduler.next_interaction_id()
        lifecycle = self.lifecycle_manager.start(interaction_id)
        result = await self.coordinator.run(coroutine)
        return interaction_id, lifecycle, result

