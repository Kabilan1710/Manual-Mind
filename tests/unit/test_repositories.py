def test_repository_layout_imports():
    from app.domains.chat.repository import ChatHistoryRepository
    from app.domains.manuals.repository import ManualRepository

    assert ChatHistoryRepository is not None
    assert ManualRepository is not None

