from copy import deepcopy
import pytest
from modules.state import Campus
from modules.fees import DEFAULT, Ledger, issue, status, total, balance
from modules.printouts import result, voucher
from modules.cloud import Store


def sample():
    return issue("S01", 3, DEFAULT, 25, "2026-12-01")


def test_pdfs_and_discount():
    v = sample()
    assert total(DEFAULT, 25) == 53750
    assert total(DEFAULT, 100) == 5000
    assert status(v, "2026-12-01") == "Unpaid"
    assert status(v, "2026-12-02") == "Overdue"
    data = voucher(v, "S01")
    assert data.startswith(b"%PDF") and data.count(b"/Type /Page\n") == 3
    assert result("S01", ["A", "B"], [None, 99]).startswith(b"%PDF")


@pytest.mark.parametrize(
    "change",
    [
        {"percent": 101},
        {"student": "missing"},
        {"payments": [["2026-12-02", 60000]]},
        {"pending": 500},
        {"term": 0},
        {"amounts": [-1] * 5},
        {"due": "2026-02-31"},
    ],
)
def test_bad_import(change):
    db = Campus()
    old = db.snapshot()
    with pytest.raises(ValueError):
        db.save(old | {"vouchers": [sample() | change]})
    assert db.snapshot() == old


def test_queue_and_undo():
    db = Campus()
    v = sample()
    w = issue("S02", 1, DEFAULT, 0, "2026-11-01")
    v["pending"] = 100
    w["pending"] = 70000
    db.save(db.snapshot() | dict(vouchers=[v, w], queue=[w["number"], v["number"]]))
    d = db.snapshot()
    ledger = Ledger(d["vouchers"], d["queue"])
    for mode in ("Semester", "Earliest due", "Highest balance"):
        assert ledger.ordered(mode)[0] == w
    assert ledger.due.pop()[1] == w["number"]
    assert ledger.process("2026-11-01") == w["number"]
    assert balance(ledger.index[w["number"]]) == 0
    ledger.process("2026-11-02")
    assert status(ledger.index[v["number"]], "2026-11-02") == "Partial"
    d["queue"] = list(ledger.requests)
    db.save(d)
    db.restore()
    assert len(db.queue) == 2
    db.restore(True)
    assert db.snapshot() == d
    with pytest.raises(ValueError):
        db.save(d | dict(vouchers=[sample(), sample()]))


def test_conflict_and_viewer(monkeypatch):
    db = Campus()
    old = db.snapshot()
    db.save(old)
    store = Store("https://example.invalid", "sb_publishable_test")
    store.role = "admin"
    store.revision = 7
    store.expiry = float("inf")
    db.store = store
    calls = []

    def conflict(method, path, body):
        calls.append((method, path, body))
        return []

    monkeypatch.setattr(store, "request", conflict)
    with pytest.raises(ValueError, match="Reload"):
        db.restore()
    assert db.undo and not db.redo and db.snapshot() == old
    assert "revision=eq.7" in calls[0][1] and calls[0][2]["revision"] == 8
    store.role = "viewer"
    with pytest.raises(ValueError, match="read-only"):
        db.save(old)
    assert len(calls) == 1


def test_admin_sync(monkeypatch):
    from modules.cloud import connect

    remote = {"records": None, "revision": 0}
    store = Store("https://example.invalid", "sb_publishable_test")

    def request(method, path, body=None):
        if method == "POST":
            return dict(
                user={"app_metadata": {"campus_role": "admin"}},
                access_token="example",
                refresh_token="example",
                expires_in=3600,
            )
        if method == "PATCH":
            remote.update(deepcopy(body))
        return [deepcopy(remote)]

    monkeypatch.setattr(store, "request", request)
    store.authenticate("password", {})
    db = connect(store)
    assert store.revision == 1
    db.save(db.snapshot() | dict(vouchers=[sample()]))
    assert connect(store).snapshot() == db.snapshot()
    db.restore()
    assert not connect(store).vouchers
