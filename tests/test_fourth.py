import pytest
from algorithms.graphs import *
from algorithms.memory import *


def test_graph():
    g = Graph("abcd", [("a", "b", 4), ("a", "c", 1), ("c", "b", 2)])
    assert g.shortest("a", "b") == (3, ["a", "c", "b"])
    assert g.shortest("a", "d") == (inf, []) and g.cycle()
    assert list(g.bfs("a")) == list(g.dfs("a")) == list("abc")
    assert g.matrix()[0] == [None, 4, 1, None] and len(g.lists()) == 4
    for method in ("Prim", "Kruskal"):
        assert sum(w for u, v, w in g.forest(method)) == 3
    g.remove("a", "b")
    assert not g.cycle()
    g.add("a", "b", -1)
    with pytest.raises(ValueError):
        g.shortest("a", "b")


def test_dag():
    g = Graph("abc", ["ab", "bc"], True)
    assert g.topo() == g.closure()["a"] == list("abc")
    g.add("c", "a")
    assert g.cycle()
    with pytest.raises(ValueError):
        g.topo()


@pytest.mark.parametrize("policy,victim", [("FIFO", "a"), ("LRU", "b"), ("LFU", "b")])
def test_memory(policy, victim):
    assert list(cache("abac", 2, policy))[-1]["evicted"] == victim
    assert list(external([-1, 3, 2, 3], 2)) == [-1, 2, 3, 3] and not list(external([]))
    assert measure(5)["compact bytes"] > 0
