import pytest
from app.main import init_db
from app.mind import _apply, connect, DATA_DIR

def test_pip_returns_to_his_code_and_keeps_notes():
    init_db()
    _apply({"type": "make", "title": "radio", "files": {"index.html": "<p>beep</p>"}, "note": "add a dial next"})
    _apply({"type": "open", "title": "radio"})
    with connect() as db:
        assert "beep" in db.execute("SELECT value FROM state WHERE key='opened'").fetchone()[0]
    assert "add a dial next" in (DATA_DIR / "workshop" / "correspondence.md").read_text()
    with pytest.raises(ValueError):
        _apply({"type": "open", "title": "../brain"})
