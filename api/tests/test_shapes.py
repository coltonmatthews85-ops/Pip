import pytest
from app.buildcode import run
from app.main import init_db, world
from app.mind import _apply

def test_shapes_signs_and_redecorating():
    got = run("cone(0,2,0,1,1,'#aa3333')\ncylinder(0,0,0,1,2,'#888888', anim='spin')\nsign(1,1,1,2,1,'<svg></svg>')")
    assert [p["shape"] for p in got] == ["cone", "cylinder", "sign"]
    for bad in ["sphere(0,0,0,1,'#ffffff', anim='explode')", "sign(0,0,0,1,1,'hello')"]:
        with pytest.raises(ValueError):
            run(bad)
    init_db()
    _apply({"type": "build", "title": "hut", "code": "box(0,0,0,1,1,1,'#ffffff')"})
    old = world()["builds"][-1]["id"]
    with pytest.raises(ValueError):
        _apply({"type": "build", "title": "hut", "code": "oops(", "target": f"build:{old}"})
    assert world()["builds"][-1]["id"] == old
    _apply({"type": "open", "target": f"build:{old}"})
    _apply({"type": "build", "title": "hut2", "code": "sphere(0,0,0,1,'#ffffff')", "target": f"build:{old}"})
    assert old not in [b["id"] for b in world()["builds"]]
