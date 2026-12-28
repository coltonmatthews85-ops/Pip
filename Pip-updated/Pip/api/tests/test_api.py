from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health_is_public():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["service"] == "pip-api"

def test_auth_status_is_public_for_local_setup():
    response = client.get("/auth/status")
    assert response.status_code == 200
    assert "required" in response.json()

def test_profile_has_persistent_fields():
    response = client.get("/profile")
    assert response.status_code == 200
    assert "coins" in response.json()
    assert "interests" in response.json()

def test_world_starts_blank_with_a_position():
    response = client.get("/world")
    assert response.status_code == 200
    assert isinstance(response.json()["objects"], list)
    assert "position" in response.json()

def test_integrations_are_explicitly_unconnected():
    response = client.get("/integrations")
    assert response.status_code == 200
    assert all(item["status"] != "connected" for item in response.json())

def test_wallet_is_virtual_only():
    response = client.get("/wallet")
    assert response.status_code == 200
    assert response.json()["is_real_money"] is False

def test_agent_status_exposes_disabled_default():
    response = client.get("/mind/agent/status")
    assert response.status_code == 200
    assert response.json()["external_tools_enabled"] is False

def test_virtual_shop_is_available():
    response = client.get("/shop/items")
    assert response.status_code == 200
    assert len(response.json()) >= 3
    assert all(item["price"] > 0 for item in response.json())

def test_order_history_is_available():
    response = client.get("/shop/orders")
    assert response.status_code == 200
    assert isinstance(response.json(), list)
