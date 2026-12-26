from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["service"] == "pip-api"

def test_profile_has_persistent_fields():
    response = client.get("/profile")
    assert response.status_code == 200
    assert "coins" in response.json()
    assert "interests" in response.json()

def test_world_has_starter_objects():
    response = client.get("/world")
    assert response.status_code == 200
    assert len(response.json()["objects"]) >= 3
