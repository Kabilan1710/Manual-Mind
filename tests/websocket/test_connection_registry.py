from app.domains.interactions.websocket.connection_registry import ConnectionRegistry


def test_connection_registry_adds_and_removes_connections():
    registry = ConnectionRegistry()
    dummy = object()
    registry.add("s1", "c1", dummy)
    assert registry.connections("s1") == [dummy]
    registry.remove("s1", "c1")
    assert registry.connections("s1") == []

