from __future__ import annotations


class SourceCoverageChecker:
    def check(self, answer: str, citations: list[dict]) -> bool:
        return bool(answer.strip()) and bool(citations)

