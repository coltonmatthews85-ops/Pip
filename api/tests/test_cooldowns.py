from app.feelings import blocked, current
from app.main import init_db
from app.mind import _apply, connect

def test_full_pip_cannot_spam_eat_and_props_work():
    init_db()
    _apply({"type": "eat"})
    with connect() as db:
        db.execute("INSERT OR REPLACE INTO state(key,value) VALUES('wonder','10')")
        assert "eat" in blocked(db)
    _apply({"type": "stargaze"})
    with connect() as db:
        assert current(db)["wonder"] >= 35 and "stargaze" in blocked(db)
