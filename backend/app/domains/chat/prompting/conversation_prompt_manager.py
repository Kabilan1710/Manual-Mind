from __future__ import annotations

from app.domains.chat.prompting.dynamic_prompt_builder import DynamicPromptBuilder
from app.domains.chat.prompting.prompt_strategy_selector import PromptStrategySelector


class ConversationPromptManager:
    def __init__(
        self,
        strategy_selector: PromptStrategySelector | None = None,
        prompt_builder: DynamicPromptBuilder | None = None,
    ) -> None:
        self.strategy_selector = strategy_selector or PromptStrategySelector()
        self.prompt_builder = prompt_builder or DynamicPromptBuilder()

    def build(
        self,
        question: str,
        memory: str,
        grounded_context: str,
        intent: str,
        troubleshooting: dict,
        low_confidence: bool,
    ) -> str:
        strategy = self.strategy_selector.select(intent, bool(troubleshooting.get("active")), low_confidence)
        return self.prompt_builder.build(strategy, question, memory, grounded_context, intent, troubleshooting)

