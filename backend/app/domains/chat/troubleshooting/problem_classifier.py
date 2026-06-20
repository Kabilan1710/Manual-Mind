from __future__ import annotations


class ProblemClassifier:
    def classify(self, intent: str, query: str) -> str:
        lowered = query.lower()
        if intent != "troubleshooting":
            return "non_troubleshooting"
        if "power" in lowered or "start" in lowered or "turn on" in lowered:
            return "power_issue"
        if "connect" in lowered or "wifi" in lowered or "pair" in lowered:
            return "connectivity_issue"
        if "error" in lowered or "code" in lowered:
            return "error_code_issue"
        return "general_fault"

