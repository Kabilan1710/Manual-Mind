from app.domains.chat.intent.query_understanding_engine import QueryUnderstanding
from app.domains.chat.memory.session_context_manager import SessionContext
from app.domains.chat.troubleshooting.troubleshooting_engine import TroubleshootingEngine


def test_troubleshooting_engine_generates_next_step():
    understanding = QueryUnderstanding(
        normalized_query="The device will not start and shows error E-10",
        intent="troubleshooting",
        device_mentions=[],
        error_codes=["E-10"],
    )
    context = SessionContext(session_id="s1", summary="", short_term_memory=[])
    result = TroubleshootingEngine().run(understanding, context)
    assert result.active is True
    assert result.next_step is not None

