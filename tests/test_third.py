import pytest
from random import Random
from algorithms.sorting import *
from algorithms.text import *


@pytest.mark.parametrize("method", METHODS)
def test_sort(method):
    rng = Random(12)
    for a in [
        [],
        [1],
        [4, 4, 4],
        list(range(50)),
        [rng.randrange(-99, 99) for _ in range(100)],
    ]:
        assert run(a, method)[0] == sorted(a)
        for k in range(len(a)):
            assert select(a, k) == sorted(a)[k]
    with pytest.raises(IndexError):
        select([], 0)


@pytest.mark.parametrize("s", ["", "a", "xxxx", "🍎abc🍎", "ababacaba"])
def test_text(s):
    assert decode(*encode(s)) == s
    for p in ["", s, "aba", "b", "xyz", s[1:]]:
        assert brute(s, p) == boyer(s, p) == kmp(s, p) == s.find(p)


def test_dp():
    assert chain([10, 30, 5, 60]) == 4500
    assert align("kitten", "sitting")[0] == 3
    assert list(suffix("abc").complete("b")) == ["bc"]
    p, f, t = index({"one": "Tea team tea"})
    assert f["tea"] == 2 and p["team"] == ["one"]
    assert (
        list(t.compress().complete("te")) == list(t.complete("te")) == ["tea", "team"]
    )
    with pytest.raises(ValueError):
        decode("1", {"a": "0"})
