import pytest
from fastapi.testclient import TestClient
from app.main import app, init_db
from app.life import tick
from app.workshop import save_tool

def test_pip_walks_with_nobody_watching():
    init_db()
    seen = {(round(s["pip_x"], 1), round(s["pip_z"], 1)) for s in (tick() for _ in range(60))}
    assert len(seen) > 5

def test_workshop_rejects_broken_code_and_keeps_versions(tmp_path):
    with pytest.raises(ValueError):
        save_tool(tmp_path, "bad", {"a.py": "def ("})
    with pytest.raises(ValueError):
        save_tool(tmp_path, "bad", {"../a.py": "x=1"})
    assert save_tool(tmp_path, "ok", {"a.py": "x=1"}).name == "v1"
    assert save_tool(tmp_path, "ok", {"a.py": "x=2"}).name == "v2"
