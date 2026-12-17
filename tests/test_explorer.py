import pytest
from modules.explorer import DEMOS, execute, trace


@pytest.mark.parametrize("name", DEMOS)
def test_demo(name):
    fn, args, cost, allowed = DEMOS[name]
    ops = list(allowed.items())[:1] if allowed else []
    execute(name, args, ops)
    assert trace(name, args, ops)


def test_guard():
    with pytest.raises(ValueError):
        execute("Directory traversal", ["/"], [])
    with pytest.raises(ValueError):
        execute("Stack", [[]], [["__init__", []]])
