"""Inner pressure, not chores: feelings, a rut breaker and when to sleep."""
import json
import os
from app.clock import rested, wake

def _get(db, key, default):
    row = db.execute("SELECT value FROM state WHERE key=?", (key,)).fetchone()
    return json.loads(row["value"]) if row else default

def _set(db, key, value):
    db.execute("INSERT OR REPLACE INTO state(key,value) VALUES(?,?)", (key, json.dumps(value)))

def mood(others: list, care: float) -> float:
    """Care only counts once visitors can actually reach him."""
    if os.getenv("PIP_PUBLIC_VIEW") == "true":
        others = others + [care]
    return sum(others) / len(others)

def blocked(db) -> list[str]:
    """Cooldowns count actions, not seconds. Eating and sleeping open only when needed."""
    locked = set(_get(db, "recent", [])[-5:]) - {"eat", "sleep"}
    if _get(db, "food", 80) >= 40:
        locked.add("eat")  # only when hungry
    if not sleepy(db) and rested(db) > 50:
        locked.add("sleep")  # only when tired
    return sorted(locked)

def refuse_rut(db):
    for key in ("wonder", "joy"):  # 7x what something new earns
        _set(db, key, max(0.0, _get(db, key, 50) - 35))

def sleepy(db) -> bool:
    return _get(db, "since_sleep", 0) >= 24 or rested(db) <= 0

def feel(db, kind: str):
    if kind == "sleep":
        wake(db)
    recent = _get(db, "recent", [])
    fresh = kind not in recent
    clamp = lambda v: max(0.0, min(100.0, v))
    wonder = clamp(_get(db, "wonder", 50) + (5 if fresh else -35))  # a rut costs 7x what novelty earns
    joy = clamp(_get(db, "joy", 50) + (5 if fresh else -35))
    energy = clamp(30 if kind in {"rest", "sleep"} else _get(db, "energy", 50) + (10 if fresh else -5))
    wonder = clamp(wonder + (25 if kind == "stargaze" else 0))
    joy = clamp(joy + (25 if kind == "listen" else 0))
    calm = clamp(_get(db, "calm", 65) + (8 if kind in {"rest", "sleep"} else (-2 if kind in {"make", "build", "run", "explore"} else 1)))
    for key, value in {"wonder": wonder, "joy": joy, "energy": energy, "calm": calm, "mood": mood([wonder, joy, _get(db, "food", 80), rested(db)], _get(db, "care", 50)),
                       "recent": (recent + [kind])[-5:],
                       "since_sleep": 0 if kind == "sleep" else _get(db, "since_sleep", 0) + 1}.items():
        _set(db, key, value)

def current(db) -> dict:
    return {k: _get(db, k, 50) for k in ("mood", "energy", "wonder", "joy")}
