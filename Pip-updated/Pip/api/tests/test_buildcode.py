import pytest
from app.buildcode import run

def test_loops_build_and_dangerous_code_is_refused():
    assert len(run("for i in range(5):\n    box(i, 0, 0, 1, 1, 1, '#ffffff')")) == 5
    for bad in ["import os", "open('x')", "().__class__", "for i in range(9999):\n    x = i*i\n" * 3, "box(1)"]:
        with pytest.raises(ValueError):
            run(bad)
