from app import hobbies
from app.main import init_db
from app.mind import connect

def test_hobby_grows_fades_and_returns():
    init_db()
    for _ in range(3):
        result = hobbies.engage("Trains")
    assert result == "active"
    with connect() as db:
        db.execute("UPDATE hobbies SET last_at='2000-01-01T00:00:00+00:00'")
    found = next(h for h in hobbies.all_hobbies() if h["name"] == "trains")
    assert found["stage"] == "dormant" and found["practice"] >= 3
    assert hobbies.engage("trains") == "rediscovered"
