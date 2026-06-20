from __future__ import annotations

from app.domains.chat.guard.claim_verifier import ClaimVerifier
from app.domains.chat.guard.consistency_validator import ConsistencyValidator
from app.domains.chat.guard.source_coverage_checker import SourceCoverageChecker


class HallucinationGuard:
    def __init__(
        self,
        claim_verifier: ClaimVerifier | None = None,
        coverage_checker: SourceCoverageChecker | None = None,
        consistency_validator: ConsistencyValidator | None = None,
    ) -> None:
        self.claim_verifier = claim_verifier or ClaimVerifier()
        self.coverage_checker = coverage_checker or SourceCoverageChecker()
        self.consistency_validator = consistency_validator or ConsistencyValidator()

    def validate(self, answer: str, context: str, citations: list[dict]) -> list[str]:
        warnings = []
        if not self.coverage_checker.check(answer, citations):
            warnings.append("Insufficient source coverage for a grounded response.")
        claims = self.claim_verifier.unsupported_phrases(answer)
        if claims:
            warnings.append("Potentially overstated claims detected: " + ", ".join(claims))
        warnings.extend(self.consistency_validator.validate(answer, context))
        return warnings

