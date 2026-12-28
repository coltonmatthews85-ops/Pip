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


def test_diner_ideas_use_anonymous_session_and_wait_for_pips_review(monkeypatch):
    from app.visitors import mark_read

    init_db()
    monkeypatch.setattr(main, "ADMIN_PASSWORD", "a-long-test-password")
    monkeypatch.setenv("PIP_PUBLIC_VIEW", "true")
    client = TestClient(app)
    actions = [
        "Leave a tiny surprise",
        "Give Pip something fun to find",
        "Set up a bit of mischief",
    ]
    responses = [
        client.post("/visit/action", json={"spot_id": "diner-till", "action": action})
        for action in actions
    ]
    assert all(response.status_code == 200 for response in responses)
    assert client.post("/visit/action", json={"spot_id": "diner-till", "action": actions[0]}).status_code == 429

    history = client.get("/api/v1/visitor/actions")
    assert history.status_code == 200
    assert len(history.json()) == 3
    first = history.json()[0]
    assert first["status"] == "new"

    mark_read([], [], [{"id": first["id"], "keep": True, "reply": "I might try that idea."}])
    updated = client.get("/api/v1/visitor/actions")
    assert next(item for item in updated.json() if item["id"] == first["id"])["status"] == "kept"


def test_visitor_note_history_is_private_to_anonymous_session(monkeypatch):
    init_db()
    monkeypatch.setattr(main, "ADMIN_PASSWORD", "a-long-test-password")
    monkeypatch.setenv("PIP_PUBLIC_VIEW", "true")
    first = TestClient(app)
    response = first.post("/visit/message", json={"text": "session-specific note"})
    assert response.status_code == 200
    assert response.json()["id"]

    own_history = first.get("/api/v1/visitor/notes")
    assert any(item["text"] == "session-specific note" for item in own_history.json())

    second = TestClient(app)
    other_history = second.get("/api/v1/visitor/notes")
    assert all(item["text"] != "session-specific note" for item in other_history.json())
