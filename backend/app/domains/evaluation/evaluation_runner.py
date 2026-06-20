from __future__ import annotations

from app.domains.evaluation.hallucination_checker import HallucinationChecker
from app.domains.evaluation.retrieval_benchmark import RetrievalBenchmark


class EvaluationRunner:
    def __init__(
        self,
        benchmark: RetrievalBenchmark | None = None,
        hallucination_checker: HallucinationChecker | None = None,
    ) -> None:
        self.benchmark = benchmark or RetrievalBenchmark()
        self.hallucination_checker = hallucination_checker or HallucinationChecker()

    def run_grounding_check(self, answer: str, context: str) -> dict[str, float]:
        return {"hallucination_rate": self.hallucination_checker.estimate(answer, context)}

