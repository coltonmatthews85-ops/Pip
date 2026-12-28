from app.feelings import blocked, current, sleepy
from app.main import init_db
from app.mind import _apply, connect

def test_ruts_are_set_aside_and_sleep_keeps_memory():
    init_db()
    for _ in range(3):
        _apply({"type": "rest"})
    with connect() as db:
        assert "rest" in blocked(db)
        assert current(db)["wonder"] < 70
    for _ in range(24):
        _apply({"type": "journal", "detail": "x"})
    with connect() as db:
        assert sleepy(db)
    _apply({"type": "sleep", "memories": [{"file": "memory", "text": "I liked rocks.", "score": 6}]})
    with connect() as db:
        assert not sleepy(db)
