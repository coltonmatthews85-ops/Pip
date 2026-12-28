from fastapi.testclient import TestClient
from app import main, visitors
from app.main import app, init_db
from app.mind import _apply

def test_visitors_can_write_and_pip_judges_gifts(monkeypatch):
    init_db()
    monkeypatch.setattr(main, "ADMIN_PASSWORD", "a-long-test-password")
    monkeypatch.setenv("PIP_PUBLIC_VIEW", "true")
    client = TestClient(app)
    assert client.post("/visit/gift", json={"text": "apple"}).status_code == 200
    assert client.post("/visit/gift", json={"text": "apple"}).status_code == 429
    gift = visitors.waiting()["gifts"][0]
    assert _apply({"type": "gift", "target": gift["id"], "keep": True})["verified"]
    assert _apply({"type": "eat"})["verified"]
