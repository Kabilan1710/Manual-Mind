from __future__ import annotations


class HallucinationChecker:
    """Lightweight grounding check for benchmark runs."""

    def estimate(self, answer: str, context: str) -> float:
        answer_terms = {term.lower().strip(".,:;") for term in answer.split() if len(term) > 4}
        context_terms = {term.lower().strip(".,:;") for term in context.split() if len(term) > 4}
        if not answer_terms:
            return 0.0
        unsupported = answer_terms - context_terms
        return round(len(unsupported) / len(answer_terms), 3)

