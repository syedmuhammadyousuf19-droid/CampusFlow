from modules.fees import validate_fees
from abc import ABC, abstractmethod
from copy import copy, deepcopy
from dataclasses import dataclass
import json
from pathlib import Path
from data_structures.sequences import Dynamic, Ring, Positions, Stack


@dataclass
class Record(ABC):
    code: str
    name: str

    @abstractmethod
    def label(self):
        pass

    def __lt__(self, other):
        return self.code < other.code


class Student(Record):
    def label(self):
        return f"{self.name} · {self.code}"


class Course(Record):
    def label(self):
        return f"{self.code} · {self.name}"


def copies():
    original = [[70]]
    shallow, deep = copy(original), deepcopy(original)
    original[0][0] = 90
    return dict(original=original, shallow=shallow, deep=deep)


def validate(d):
    def check(ok):
        if not ok:
            raise ValueError("Invalid campus data, duplicate ID or missing reference")

    check(
        isinstance(d, dict)
        and set(d) - {"vouchers", "queue"}
        == set("students courses marks history tickets".split())
    )
    check(
        all(
            type(rows) == list
            and len(rows) <= 500
            and all(type(r) == list for r in rows)
            for key, rows in d.items()
            if key not in ("vouchers", "queue")
        )
    )

    def string(x):
        return isinstance(x, str) and 0 < len(x.strip()) <= 100

    for k in ("students", "courses"):
        check(all(len(r) == 2 and all(map(string, r)) for r in d[k]))
        check(len({r[0] for r in d[k]}) == len(d[k]))
    ids, codes = ([r[0] for r in d[k]] for k in ("students", "courses"))
    validate_fees(d.get("vouchers", []), ids, d.get("queue", []))
    check(len(d["marks"]) == len(ids))
    check(
        all(
            len(row) == len(codes)
            and all(x is None or type(x) == int and 0 <= x <= 100 for x in row)
            for row in d["marks"]
        )
    )
    check(all(len(r) == 2 and r[0] in ids and r[1] in codes for r in d["history"]))
    check(len(set(map(tuple, d["history"]))) == len(d["history"]))
    check(
        all(
            len(r) == 3
            and r[0] in ids
            and string(r[1])
            and type(r[2]) == int
            and 1 <= r[2] <= 5
            for r in d["tickets"]
        )
    )


class Campus:
    store = None

    def __init__(self):
        self.undo, self.redo = Stack(), Stack()
        self.recent = Positions()
        self.load(json.loads(Path("data/sample.json").read_text()))

    def load(self, d):
        validate(d)
        self.students = Dynamic(Student(*r) for r in d["students"])
        self.courses = [Course(*r) for r in d["courses"]]
        self.history = Positions()
        for r in d["history"]:
            self.history.append(r)
        self.tickets = Ring(d["tickets"])
        self.vouchers = deepcopy(d.get("vouchers", []))
        self.queue = list(d.get("queue", []))
        self.marks = deepcopy(d["marks"])

    def snapshot(self):
        return dict(
            students=[[s.code, s.name] for s in self.students],
            courses=[[c.code, c.name] for c in self.courses],
            vouchers=deepcopy(self.vouchers),
            queue=list(self.queue),
            marks=deepcopy(self.marks),
            history=list(self.history),
            tickets=list(self.tickets),
        )

    def persist(self, d):
        validate(d)
        if len(json.dumps(d).encode()) > 2000000:
            raise ValueError("Snapshot exceeds the 2 MB export limit.")
        if self.store:
            self.store.sync(d)

    def save(self, d):
        self.persist(d)
        old = self.snapshot()
        self.load(d)
        self.undo.push(old)
        self.redo = Stack()

    def restore(self, forward=False):
        source, target = (self.redo, self.undo) if forward else (self.undo, self.redo)
        if source:
            self.persist(source.top())
            target.push(self.snapshot())
            self.load(source.pop())
