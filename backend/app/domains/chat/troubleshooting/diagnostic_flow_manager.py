from __future__ import annotations


class DiagnosticFlowManager:
    def update_state(self, state: dict, problem_type: str, next_step: str | None) -> dict:
        updated = dict(state or {})
        updated["problem_type"] = problem_type
        updated["step_index"] = int(updated.get("step_index", 0)) + 1
        if next_step:
            updated["next_step"] = next_step
        return updated

