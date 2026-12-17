import pytest
from modules.state import *
from algorithms.basics import *
from data_structures.sequences import *


def test_records():
    db = Campus()
    d = db.snapshot()
    d["students"].append(d["students"][0])
    with pytest.raises(ValueError):
        db.save(d)
    d = db.snapshot()
    d["history"] = []
    db.save(d)
    db.restore()
    assert list(db.history)
    db.restore(True)
    assert not list(db.history)
    assert copies()["deep"] == [[70]] and db.students[1] < db.students[0]


def test_sequences():
    a = Dynamic(range(10))
    a.insert(1, 42)
    assert a.find(42) == 1 and a.pop(1) == 42 and a.copies == 15
    q = Ring([1, 2])
    assert q.dequeue() == 1
    q.enqueue(3)
    q.enqueue(4, True)
    assert list(q) == [4, 2, 3] and q.dequeue(True) == 3
    with pytest.raises(IndexError):
        Ring().dequeue()
    assert balanced("({})") and not balanced("([)]")
    assert tags("<p><br></p>") and not tags("<p></q>")
    assert reverse("abc") == "cba" and caesar("Z!", 1) == "A!"
    assert compact([1])[0] == 1


def test_links():
    s = Single()
    s.push(1)
    s.enqueue(2)
    assert list(s) == [1, 2] and s.dequeue() == 1 and s.pop() == 2
    c = Circle()
    c.add(1)
    c.add(2)
    assert [c.rotate() for _ in range(3)] == [1, 2, 1]
    assert c.remove() == 2
    p = Positions()
    p.append(3)
    pos = p.append(2)
    p.sort()
    assert list(p) == [2, 3]
    p.access(3)
    assert p.pop(False) == 3
    with pytest.raises(ValueError):
        p.delete(pos)


def test_recursion():
    assert factorial(5) == iterative(5) == 120
    assert binary([], 2) == -1 and binary([1, 2, 3], 3) == 2
    assert split_sum([1, 2, 3]) == 6 and len(permutations("abc")) == 6
    assert list(directories("data")) and len(list(benchmark(10))) == 3
    assert growth(3)["exponential"] == 8


def test_invalid_data_atomic():
    db = Campus()
    before = db.snapshot()
    for wrong in [
        {"history": [["missing", "SE101"]]},
        {"marks": []},
        {"tickets": [["S01", "", 8]]},
    ]:
        with pytest.raises(ValueError):
            db.save(before | wrong)
        assert db.snapshot() == before
    db.save(json.loads(json.dumps(before)))
    assert db.snapshot() == before


def test_fixed_and_positions():
    a = Fixed(3)
    a.set(2, "x")
    assert a.get(2) == "x"
    with pytest.raises(IndexError):
        a.set(3, "z")
    p = Positions()
    p.access("A")
    p.access("B")
    p.access("A")
    assert list(p) == ["A", "B"] and p.counts["A"] == 2
