import pytest
from random import Random
from data_structures.trees import *
from data_structures.maps import *
from data_structures.priority import *


def test_tree():
    t = array_tree([1, 2, 3, 4])
    assert t.height() == t.depth(4) == 2 and list(t.breadth()) == [1, 2, 3, 4]
    assert list(t.traverse("in")) == [4, 2, 1, 3]
    assert list(t.traverse("post")) == [4, 2, 3, 1]
    assert evaluate(expression("(3+4)*2")) == 14
    with pytest.raises(ValueError):
        expression("open(0)")


@pytest.mark.parametrize(
    "tree",
    [Search(k) for k in ["BST", "AVL", "Splay", "RB"]]
    + [BTree(), BTree(3, 5), BTree(3, 6)],
)
def test_balancing(tree):
    def check(p):
        if not p:
            return 0
        if isinstance(p, Page):
            assert (0 if p is tree.root else tree.a - 1) <= len(p.keys) < tree.b
            if not p.children:
                return 1
            assert len(p.children) == len(p.keys) + 1
            levels = {check(c) for c in p.children}
            assert len(levels) == 1
            return 1 + levels.pop()
        a, b = check(p.left), check(p.right)
        assert p.height == 1 + max(height(p.left), height(p.right))
        if tree.kind == "AVL":
            assert abs(a - b) <= 1
        if tree.kind == "RB":
            assert a == b and not red(p.right) and not (p.red and red(p.left))
            assert p is not tree.root or not p.red
            return a + int(not p.red)
        return max(a, b) + 1

    rng = Random(17)
    keys = list(range(90))
    ref = set()
    for op in ["insert", "delete"]:
        rng.shuffle(keys)
        for k in keys:
            if op == "insert":
                tree.insert(k)
                tree.insert(k)
                ref.add(k)
                assert tree.find(k)
                if getattr(tree, "kind", "") == "Splay":
                    assert tree.root.key == k
            else:
                assert tree.delete(k) and not tree.delete(k)
                ref.remove(k)
            assert list(tree) == sorted(ref)
            check(tree.root)


@pytest.mark.parametrize("m", [Pairs(), Pairs(True), Hash(), Hash(True), Skip()])
def test_maps(m):
    for i in range(100):
        m[str(i)] = i
    for i in range(0, 100, 2):
        del m[str(i)]
    assert dict(m) == {str(i): i for i in range(1, 100, 2)}
    with pytest.raises(KeyError):
        del m["missing"]


def test_priority():
    for pq in [ListPQ(), ListPQ(True), Heap()]:
        for k in [3, 2, 2, 1]:
            pq.add(k)
        assert [pq.pop() for _ in range(4)] == [1, 2, 2, 3]
        with pytest.raises(IndexError):
            pq.pop()
    h = Heap([2, 5, 7], True)
    loc = h.add(3)
    h.update(loc, 10)
    assert h.pop() == 10 and h.pop() == 7
    with pytest.raises(ValueError):
        h.update(loc, 1)
    for mode in ["bag", "set", "multimap"]:
        c = Collection(mode)
        c.add("x", 2)
        c.add("x", 3)
        c.remove("x")
        assert len(c.map) == int(mode != "set")
