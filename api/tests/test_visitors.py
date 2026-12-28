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


def test_picture_offerings_are_persisted(monkeypatch):
    import base64
    from app.mind import connect

    init_db()
    monkeypatch.setattr(main, "ADMIN_PASSWORD", "a-long-test-password")
    monkeypatch.setenv("PIP_PUBLIC_VIEW", "true")
    monkeypatch.setenv("PIP_PUBLIC_UPLOADS_ENABLED", "true")
    visitors._last.clear()
    image_data = "data:image/png;base64," + base64.b64encode(bytes.fromhex("89504e470d0a1a0a") + b"Pip test image").decode("ascii")
    client = TestClient(app)
    response = client.post("/visit/message", json={"text": "picture persistence test", "image_data": image_data})
    assert response.status_code == 200
    with connect() as db:
        row = db.execute("SELECT image_data FROM visits WHERE text=? ORDER BY id DESC LIMIT 1", ("picture persistence test",)).fetchone()
    assert row is not None
    assert row["image_data"] == image_data
