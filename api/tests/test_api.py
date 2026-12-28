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

def test_profile_has_public_fields_and_no_economy():
    response = client.get("/profile")
    assert response.status_code == 200
    assert "interests" in response.json()
    assert "coins" not in response.json()

def test_world_starts_blank_with_a_position():
    response = client.get("/world")
    assert response.status_code == 200
    assert isinstance(response.json()["objects"], list)
    assert "position" in response.json()

def test_integrations_are_explicitly_unconnected():
    response = client.get("/integrations")
    assert response.status_code == 200
    assert all(item["status"] != "connected" for item in response.json())

def test_wallet_endpoint_is_removed():
    response = client.get("/wallet")
    assert response.status_code == 404

def test_agent_status_exposes_disabled_default():
    response = client.get("/mind/agent/status")
    assert response.status_code == 200
    assert response.json()["external_tools_enabled"] is False

def test_shop_endpoint_is_removed():
    response = client.get("/shop/items")
    assert response.status_code == 404

def test_shop_order_endpoint_is_removed():
    response = client.get("/shop/orders")
    assert response.status_code == 404
