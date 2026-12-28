from fastapi.testclient import TestClient
from app import main
from app.main import app, init_db

def test_watchers_can_look_but_not_touch(monkeypatch):
    init_db()
    monkeypatch.setattr(main, "ADMIN_PASSWORD", "a-long-test-password")
    monkeypatch.setenv("PIP_PUBLIC_VIEW", "true")
    client = TestClient(app)
    assert client.get("/world").status_code == 200
    assert client.get("/diary").status_code == 401
    assert client.post("/world/position", json={"x": 1, "z": 1}).status_code == 401
