from app.domains.evaluation.hallucination_checker import HallucinationChecker


def test_hallucination_checker_estimates_unsupported_terms():
    rate = HallucinationChecker().estimate("Reset device with blue lever", "Reset device with button")
    assert rate > 0

