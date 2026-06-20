from app.domains.chat.memory.memory_retriever import MemoryRetriever
from app.domains.chat.memory.session_context_manager import SessionContext


def test_memory_retriever_includes_summary_and_recent_turns():
    context = SessionContext(
        session_id="abc",
        summary="User is diagnosing a startup fault on model PX-200.",
        short_term_memory=[{"question": "It will not start", "response": "Check power."}],
        troubleshooting_state={"problem_type": "power_issue"},
        device_name="PX-200",
        device_type="industrial",
    )
    prompt = MemoryRetriever().memory_prompt(context)
    assert "startup fault" in prompt
    assert "It will not start" in prompt

