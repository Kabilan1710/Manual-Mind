from __future__ import annotations

from uuid import uuid4


class InteractionScheduler:
    def next_interaction_id(self) -> str:
        return uuid4().hex

