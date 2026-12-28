from fastapi.testclient import TestClient
from app.main import app, init_db
from app.mind import _apply

def test_diary_and_sealed_page():
    init_db()
    _apply({"type": "make", "title": "planes", "files": {"index.html": "<p>zoom</p>"}, "self": "I like planes."})
    client = TestClient(app)
    assert "planes" in client.get("/diary").text
    page = client.get("/pages/planes")
    assert page.text == "<p>zoom</p>" and page.headers["content-security-policy"].startswith("sandbox")
    assert client.get("/pages/nothing").status_code == 404
