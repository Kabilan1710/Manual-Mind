from app.domains.interactions.troubleshooting.interactive_troubleshooter import InteractiveTroubleshooter


def test_interactive_troubleshooter_starts_live_session():
    session = InteractiveTroubleshooter().start("sess-1", {"active": True, "problem_type": "power_issue", "next_step": "Check power"})
    assert session.status == "active"
    assert session.progress["problem_type"] == "power_issue"

