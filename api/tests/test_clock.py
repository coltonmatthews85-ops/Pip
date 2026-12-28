from app.clock import changes, pip_time, rested
from app.feelings import sleepy
from app.main import init_db
from app.mind import _apply, connect

def test_tired_pip_sleeps_and_notices_changes():
    init_db()
    with connect() as db:
        db.execute("INSERT OR REPLACE INTO state(key,value) VALUES('woke','0')")
        assert rested(db) == 0 and sleepy(db)
        assert 0 <= pip_time(db)["hour"] < 24
    _apply({"type": "sleep", "memories": [{"file": "memory", "text": "Slept well."}]})
    with connect() as db:
        assert rested(db) > 99 and not sleepy(db)
        changes(db, ["hut"])
        assert changes(db, ["tower"]) == {"appeared": ["tower"], "gone": ["hut"]}
