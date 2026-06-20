from __future__ import annotations


class WorkflowProgressTracker:
    def snapshot(self, troubleshooting: dict) -> dict:
        return {
            "active": troubleshooting.get("active", False),
            "problem_type": troubleshooting.get("problem_type"),
            "next_step": troubleshooting.get("next_step"),
        }

