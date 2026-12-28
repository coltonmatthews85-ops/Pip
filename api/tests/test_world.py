from app.main import init_db, world
from app.mind import _apply

def test_building_is_instant_and_can_be_paused_or_removed():
    init_db()
    _apply({"type": "build", "title": "hut", "code": "box(3, 0, 3, 1, 1, 1, '#ffffff')"})
    hut = world()["builds"][-1]
    assert hut["done"] is True
    _apply({"type": "pause", "target": f"build:{hut['id']}"})
    assert world()["builds"][-1]["done"] is False
    _apply({"type": "demolish", "target": f"build:{hut['id']}"})
    assert hut["id"] not in [b["id"] for b in world()["builds"]]
