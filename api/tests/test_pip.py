import pytest
from app.main import init_db
from app.mind import _apply
from app.research import is_public, look_up

def test_only_the_given_abilities():
    init_db()
    for gone in ("draw", "shop", "place"):
        with pytest.raises(ValueError):
            _apply({"type": gone, "title": "x"})

def test_internet_cannot_reach_private_addresses():
    assert not is_public("127.0.0.1") and not is_public("10.0.0.5") and not is_public("169.254.169.254")
    assert is_public("93.184.216.34")
    with pytest.raises(ValueError):
        look_up("http://127.0.0.1:1/")
