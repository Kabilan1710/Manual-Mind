from __future__ import annotations


class TroubleshootingBenchmark:
    def completion_score(self, has_next_step: bool, has_clarifying_question: bool) -> float:
        score = 0.3
        if has_next_step:
            score += 0.4
        if has_clarifying_question:
            score += 0.3
        return round(score, 3)

