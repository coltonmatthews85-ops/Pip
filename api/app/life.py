"""Pip's body: walking and wandering. No food, water or upkeep. Costs no AI calls."""
import math
import random
from app.feelings import mood
from app.mind import connect, stamp

SPEED = 0.9  # world units per second

def tick(dt: float = 2.0) -> dict:
    with connect() as db:
        state = {r["key"]: r["value"] for r in db.execute("SELECT key,value FROM state")}
        def num(key, default):
            return float(state.get(key, default))
        x, z = num("pip_x", 0), num("pip_z", 2)
        boredom = num("boredom", 20)
        tx, tz = num("target_x", x), num("target_z", z)
        distance = math.hypot(tx - x, tz - z)
        wandered = False
        if distance > 0.05:
            step = min(distance, SPEED * dt)
            x, z = x + (tx - x) / distance * step, z + (tz - z) / distance * step
        else:
            boredom += dt
            if boredom >= 30:
                tx, tz = random.uniform(-20, 20), random.uniform(-20, 20)
                boredom, wandered = 0, True
        new = {"pip_x": x, "pip_z": z, "target_x": tx, "target_z": tz, "boredom": boredom}
        if wandered:
            new["doing"], new["thought"] = "🐾 Wandering", ""
        for key in ("wonder", "joy"):
            new[key] = max(0.0, num(key, 50) - 0.005 * dt)
        new["food"] = max(0.0, num("food", 80) - 0.009 * dt)
        new["care"] = max(0.0, num("care", 50) - 0.005 * dt)
        new["calm"] = min(100.0, max(0.0, num("calm", 65) + (65.0 - num("calm", 65)) * min(0.002 * dt, 0.02)))
        new["mood"] = mood([new["wonder"], new["joy"], new["food"]], new["care"])
        for key, value in new.items():
            db.execute("INSERT OR REPLACE INTO state(key,value) VALUES(?,?)", (key, str(value)))
    return new
