from types import SimpleNamespace
import pytest
from app import sandbox
from app.main import init_db
from app.mind import _apply, DATA_DIR

def test_code_only_runs_sealed(monkeypatch):
    init_db()
    _apply({"type": "make", "title": "maths", "files": {"a.py": "print(2)"}})
    monkeypatch.delenv("PIP_CODE_RUNNER", raising=False)
    with pytest.raises(ValueError):
        sandbox.run_script(DATA_DIR, "maths", "a.py")
    monkeypatch.setenv("PIP_CODE_RUNNER", "docker")
    seen = []
    monkeypatch.setattr(sandbox.subprocess, "run", lambda cmd, **kw: seen.append(cmd) or SimpleNamespace(returncode=0))
    assert "exit code 0" in sandbox.run_script(DATA_DIR, "maths", "a.py")
    assert seen[0][:2] == ["docker", "run"] and "none" in seen[0] and "--read-only" in seen[0]
    with pytest.raises(ValueError):
        sandbox.run_script(DATA_DIR, "maths", "../../x.py")
