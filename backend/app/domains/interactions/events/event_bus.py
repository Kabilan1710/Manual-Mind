from __future__ import annotations

import asyncio
from collections import defaultdict
from collections.abc import Awaitable, Callable

from app.domains.interactions.events.interaction_events import InteractionEvent


EventHandler = Callable[[InteractionEvent], Awaitable[None]]


class EventBus:
    def __init__(self) -> None:
        self._handlers: dict[str, list[EventHandler]] = defaultdict(list)

    def subscribe(self, event_name: str, handler: EventHandler) -> None:
        self._handlers[event_name].append(handler)

    async def publish(self, event: InteractionEvent) -> None:
        handlers = self._handlers.get(event.name, [])
        if handlers:
            await asyncio.gather(*(handler(event) for handler in handlers))

