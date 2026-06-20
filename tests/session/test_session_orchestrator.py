from app.domains.interactions.session.session_orchestrator import SessionOrchestrator


class FakePersistence:
    def ensure(self, session_id: str, **kwargs):
        return {"session_id": session_id, **kwargs}


def test_session_orchestrator_starts_context():
    orchestrator = SessionOrchestrator(FakePersistence())
    context = orchestrator.start("sess-1", device_name="PX-200")
    assert context.session_id == "sess-1"

