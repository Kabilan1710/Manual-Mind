from app.domains.evaluation.conversation_evaluator import ConversationEvaluator


def test_conversation_evaluator_scores_continuity():
    score = ConversationEvaluator().continuity_score(
        "startup fault on PX-200 after maintenance",
        "For the PX-200 startup fault, verify the power interlock after maintenance.",
    )
    assert score > 0

