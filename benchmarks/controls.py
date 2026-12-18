"""Run with python -m benchmarks.controls from the repo root. Uses an isolated session."""

import csv
import sys
from pathlib import Path
from time import perf_counter_ns

from streamlit.testing.v1 import AppTest
from algorithms.text import boyer, kmp, brute
from components.menu import PAGES
from modules.explorer import DEMOS
from algorithms.sorting import METHODS


def audit():
    out = csv.writer(sys.stdout)
    out.writerow(["page", "control", "action", "rerun_ms"])
    app = AppTest.from_file("../app.py", default_timeout=30).run()
    page = "Dashboard"

    def measure(widget, action):
        label = widget.label
        start = perf_counter_ns()
        widget.run()
        ms = (perf_counter_ns() - start) / 1e6
        out.writerow([page, label, action, round(ms, 2)])
        sys.stdout.flush()
        assert not app.exception, (page, label, app.exception)
        assert not app.error, (page, label, app.error)

    def button(label, sidebar=False):
        buttons = (app.sidebar if sidebar else app.main).button
        b = next(b for b in buttons if b.label == label)
        assert not b.disabled, label
        measure(b.click(), "press")

    def pick(label, value):
        box = next(box for box in app.main.selectbox if box.label == label)
        measure(box.set_value(value), getattr(value, "__name__", str(value)))

    def nav(n):
        nonlocal page
        page = PAGES[n][1]
        measure(app.button(key=f"nav{n}").click(), "sidebar")
        assert app.session_state.current == n

    if "--visualizer" not in sys.argv:
        for n in (1, 2, 10):
            measure(app.button(key=f"open{n}").click(), "shortcut")
            nav(0)
        for n, noun, code in [(1, "student", "T01"), (2, "course", "T02")]:
            nav(n)
            app.main.text_input[0].set_value(code)
            app.main.text_input[1].set_value("Timing demo")
            button("Add " + noun)
            pick("Choose a " + noun, code)
            button("View record")
            app.main.text_input[-1].set_value("Updated demo")
            button("Save changes")
            pick("Choose a " + noun, code)
            button("Delete " + noun)
            button("Cancel")
            button("Delete " + noun)
            button("Confirm delete " + noun)
            button("Undo", True)
            button("Redo", True)
        measure(
            app.sidebar.file_uploader[0].upload(
                "sample.json", Path("data/sample.json").read_bytes(), "application/json"
            ),
            "upload",
        )
        button("Replace records", True)
        nav(3)
        pick("Student", "S02")
        pick("Course", "SE202")
        for label in ["Register", "Withdraw", "Cancel", "Withdraw", "Confirm withdraw"]:
            button(label)
        nav(8)
        pick("Student", "S02")
        pick("Course", "SE202")
        app.number_input[0].set_value(85)
        button("Save mark")
        for m in list(METHODS)[:7]:
            pick("Rank by average", m)
        measure(app.number_input[-1].set_value(2), "second")
        nav(6)
        measure(app.number_input[0].set_value(3), "three")
        nav(11)
        measure(app.multiselect[0].set_value([("SE101", "SE202")]), "change")
        nav(4)
        pick("Student", "S01")
        measure(app.slider[0].set_value(3), "priority")
        app.main.text_input[0].set_value("Test")
        for label in ["Join queue", "Serve next · FIFO", "Serve most urgent"]:
            button(label)
        nav(10)
        for field in ("From", "To"):
            for location in next(
                b for b in app.main.selectbox if b.label == field
            ).options:
                pick(field, location)
        measure(app.multiselect[0].set_value([1]), "close road")
        for item in app.radio[0].options:
            measure(app.radio[0].set_value(item), item)
        button("Reset map")
        nav(9)
        for method in (boyer, kmp, brute):
            pick("Substring search", method)
        nav(7)
        for kind in app.main.selectbox[-1].options:
            pick("Search tree · RB denotes red-black", kind)
        for name in ["Insert", "Find", "Delete", "Reset operations"]:
            button(name)
        nav(5)
        for size in [20000, 1000]:
            measure(app.slider[0].set_value(size), size)
        nav(12)
        measure(app.slider[0].set_value(400), "allocate")
        button("Allocate and collect")
        measure(app.slider[1].set_value(5), "frames")
        for policy in ["LRU", "LFU", "FIFO"]:
            measure(app.radio[0].set_value(policy), policy)
        nav(14)
        for i in range(1, 16):
            pick("Chapter", i)
    nav(13)
    button("Append")
    button("Next step")
    button("Previous step")
    button("Undo step")
    button("Reset demonstration")
    for flag in [True, False]:
        measure(app.toggle[0].set_value(flag), str(flag))
    for name, (_, _, _, ops) in DEMOS.items():
        pick("Choose an implementation", name)
        if not ops:
            continue
        for op in ops:
            pick("Operation", op)
            if name == "Graph" and op == "topo":
                measure(app.checkbox[0].set_value(True), "directed")
            if name == "Graph" and op == "forest":
                measure(app.checkbox[0].set_value(False), "undirected")
            apply = next(
                b for b in app.main.button if b.key and b.key.endswith(":apply")
            )
            measure(apply.click(), name + " " + op)


if __name__ == "__main__":
    audit()
