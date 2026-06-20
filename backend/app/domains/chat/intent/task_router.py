from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class RetrievalPlan:
    metadata_filters: dict[str, str]
    preferred_section_types: list[str]
    top_k: int


class TaskRouter:
    def route(self, intent: str, top_k: int) -> RetrievalPlan:
        mapping = {
            "troubleshooting": ["troubleshooting", "error_code", "troubleshooting_table", "warning"],
            "installation_help": ["setup", "instruction", "warning"],
            "maintenance_guidance": ["maintenance", "warning"],
            "specification_lookup": ["specification", "table"],
            "configuration_support": ["instruction", "setup"],
            "warranty_policy": ["general"],
        }
        preferred = mapping.get(intent, ["general"])
        return RetrievalPlan(metadata_filters={}, preferred_section_types=preferred, top_k=top_k)

