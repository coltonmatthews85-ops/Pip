"""Pip's time runs 4.7x faster: his rest meter, daily log and what changed since he last looked."""
import json
import time
from datetime import datetime, timedelta, timezone

SPEED = 4.7
AWAKE_SECONDS = 16 * 3600 / SPEED  # a Pip day has 16 waking hours

def _get(db, key, default):
    row = db.execute("SELECT value FROM state WHERE key=?", (key,)).fetchone()
    return json.loads(row["value"]) if row else default

def _set(db, key, value):
    db.execute("INSERT OR REPLACE INTO state(key,value) VALUES(?,?)", (key, json.dumps(value)))

def pip_time(db) -> dict:
    born = _get(db, "born", None)
    if born is None:
        born = time.time()
        _set(db, "born", born)
    hours = (time.time() - born) * SPEED / 3600 + 8  # he first wakes at 8
    return {"day": int(hours // 24) + 1, "hour": int(hours % 24), "minute": int((hours % 1) * 60)}

def rested(db) -> float:
    """100 just after sleep, 0 after a full waking day."""
    woke = _get(db, "woke", None)
    if woke is None:
        woke = time.time()
        _set(db, "woke", woke)
    return max(0.0, 100 - (time.time() - woke) / AWAKE_SECONDS * 100)

def wake(db):
    _set(db, "woke", time.time())

def changes(db, now_seen: list[str]) -> dict:
    before = _get(db, "seen", [])
    _set(db, "seen", now_seen)
    return {"appeared": sorted(set(now_seen) - set(before))[:20], "gone": sorted(set(before) - set(now_seen))[:20]}

def write_daily_log(db, root):
    """The last week only; older lines drop off. The owner's diary keeps everything."""
    since = (datetime.now(timezone.utc) - timedelta(days=7)).isoformat()
    rows = db.execute("SELECT created_at,title FROM activity WHERE created_at>=? ORDER BY id", (since,)).fetchall()
    (root / "brain").mkdir(parents=True, exist_ok=True)
    (root / "brain" / "daily_log.md").write_text("".join(f"- {r['created_at'][:16]} {r['title']}\n" for r in rows), encoding="utf-8")
