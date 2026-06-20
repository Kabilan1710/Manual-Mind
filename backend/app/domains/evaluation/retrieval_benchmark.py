from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class RetrievalBenchmarkResult:
    retrieval_precision: float
    retrieval_recall: float
    chunk_relevance: float
    retrieval_latency_ms: float


class RetrievalBenchmark:
    def evaluate(self, expected_chunk_ids: set[str], actual_chunk_ids: list[str], latency_ms: float) -> RetrievalBenchmarkResult:
        actual = set(actual_chunk_ids)
        matches = expected_chunk_ids & actual
        precision = len(matches) / max(1, len(actual))
        recall = len(matches) / max(1, len(expected_chunk_ids))
        return RetrievalBenchmarkResult(
            retrieval_precision=round(precision, 3),
            retrieval_recall=round(recall, 3),
            chunk_relevance=round((precision + recall) / 2, 3),
            retrieval_latency_ms=latency_ms,
        )

