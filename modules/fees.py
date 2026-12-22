"""Fictional semester fees. Amounts are whole Pakistani rupees."""

from datetime import date
from uuid import uuid4
from data_structures.sequences import Dynamic, Ring, Positions
from data_structures.maps import Hash
from data_structures.priority import Heap
from data_structures.trees import BTree, Search
from algorithms.sorting import run

ITEMS = ["Tuition", "Examination", "Library", "Admission", "Miscellaneous"]
DEFAULT = [65000, 3000, 2000, 0, 0]


def total(amounts, percent):
    # Round tuition relief to the nearest rupee, half up.
    return sum(amounts) - (amounts[0] * percent + 50) // 100


def issue(student, term, amounts, percent, due):
    return dict(
        number="CF-" + uuid4().hex[:12].upper(),
        student=student,
        term=term,
        amounts=list(amounts),
        percent=percent,
        due=due,
        payments=[],
        pending=0,
    )


def balance(v):
    return total(v["amounts"], v["percent"]) - sum(
        amount for _, amount in v["payments"]
    )


def status(v, today):
    if not balance(v):
        return "Paid"
    if v["due"] < today:
        return "Overdue"
    return "Partial" if v["payments"] else "Unpaid"


def validate_fees(rows, ids, queue):
    seen = set()
    terms = set()

    def check(condition):
        if not condition:
            raise ValueError(
                "Invalid voucher, duplicate semester or incorrect payment."
            )

    def day(value):
        return isinstance(value, str) and date.fromisoformat(value).isoformat() == value

    check(
        type(rows) == list
        and len(rows) <= 500
        and type(queue) == list
        and len(queue) <= 500
    )
    for v in rows:
        check(
            isinstance(v, dict)
            and set(v)
            == set("number student term amounts percent due payments pending".split())
        )
        n = v["number"]
        check(
            isinstance(n, str)
            and n.startswith("CF-")
            and len(n) == 15
            and n[3:].isalnum()
            and n not in seen
        )
        seen.add(n)
        check(v["student"] in ids and type(v["term"]) == int and 1 <= v["term"] <= 12)
        pair = v["student"], v["term"]
        check(pair not in terms)
        terms.add(pair)
        a = v["amounts"]
        check(
            type(a) == list
            and len(a) == 5
            and all(type(x) == int and 0 <= x <= 10000000 for x in a)
        )
        check(type(v["percent"]) == int and 0 <= v["percent"] <= 100 and day(v["due"]))
        check(type(v["payments"]) == list and len(v["payments"]) <= 500)
        for payment in v["payments"]:
            check(
                type(payment) == list
                and len(payment) == 2
                and day(payment[0])
                and type(payment[1]) == int
                and payment[1] > 0
            )
        check(type(v["pending"]) == int and 0 <= v["pending"] <= balance(v))
    check(all(isinstance(n, str) for n in queue) and len(set(queue)) == len(queue))
    check(set(queue) == {v["number"] for v in rows if v["pending"]})


class Ledger:
    def __init__(self, rows, queue):
        self.rows = Dynamic(rows)
        self.index = Hash()
        self.requests = Ring(queue)
        self.archive = BTree()
        self.outstanding = Search("AVL")
        self.due = Heap()
        self.history = Positions()
        for v in self.rows:
            n = v["number"]
            self.index[n] = v
            self.archive.insert((v["term"], n))
            if balance(v):
                self.outstanding.insert((-balance(v), n))
                self.due.add((v["due"], n))
            for day, amount in v["payments"]:
                self.history.append((day, n, amount))

    def process(self, day):
        n = self.requests.dequeue()
        v = self.index[n]
        v["payments"].append([day, v["pending"]])
        v["pending"] = 0
        return n

    def ordered(self, mode):
        if mode == "Highest balance":
            return [self.index[n] for _, n in self.outstanding]
        if mode == "Semester":
            return [self.index[n] for _, n in self.archive]
        if mode == "Earliest due":
            pairs = run([(v["due"], v["number"]) for v in self.rows], "merge")[0]
            return [self.index[n] for _, n in pairs]
        return list(self.rows)[::-1]
