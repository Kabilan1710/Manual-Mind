from app.domains.chat.guard.hallucination_guard import HallucinationGuard


def test_hallucination_guard_flags_uncovered_claims():
    warnings = HallucinationGuard().validate("You should always replace the board.", "Check the fuse only.", [])
    assert warnings

