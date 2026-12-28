"""Interests that grow with practice, cool when left alone, and can come back. Nothing is deleted."""
from datetime import datetime, timezone
from app.mind import connect, stamp

HALF_LIFE_DAYS = 4

def _table(db):
    db.execute("CREATE TABLE IF NOT EXISTS hobbies (name TEXT PRIMARY KEY, heat REAL, practice INTEGER, last_at TEXT)")

def _cooled(heat: float, last_at: str) -> float:
    days = (datetime.now(timezone.utc) - datetime.fromisoformat(last_at)).total_seconds() / 86400
    return heat * 0.5 ** (max(0.0, days) / HALF_LIFE_DAYS)

def stage(heat: float, practice: int) -> str:
    if heat < 10:
        return "dormant"
    if heat < 25 and practice > 1:
        return "cooling"
    return "active" if practice >= 3 else "new"

def engage(name: str, practised: bool = True) -> str:
    name = name.strip().lower()[:80]
    with connect() as db:
        _table(db)
        row = db.execute("SELECT * FROM hobbies WHERE name=?", (name,)).fetchone()
        heat = _cooled(row["heat"], row["last_at"]) if row else 0.0
        practice = (row["practice"] if row else 0) + int(practised)
        returned = bool(row) and heat < 10
        heat += (100 - heat) * 0.25  # the hotter it is, the less one more go adds
        db.execute("INSERT OR REPLACE INTO hobbies VALUES(?,?,?,?)", (name, heat, practice, stamp()))
        if returned:
            db.execute("INSERT INTO activity(kind,title,detail,created_at) VALUES(?,?,?,?)",
                       ("interest", f"Pip got back into {name}", name, stamp()))
    return "rediscovered" if returned else stage(heat, practice)

def all_hobbies() -> list[dict]:
    with connect() as db:
        _table(db)
        rows = db.execute("SELECT * FROM hobbies").fetchall()
    out = [{"name": r["name"], "practice": r["practice"], "heat": round(_cooled(r["heat"], r["last_at"]))} for r in rows]
    for h in out:
        h["stage"] = stage(h["heat"], h["practice"])
    return sorted(out, key=lambda h: -h["heat"])[:20]
