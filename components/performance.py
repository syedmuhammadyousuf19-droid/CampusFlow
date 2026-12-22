"""Keep measurement results readable on narrow screens without a fullscreen grid."""

from components.tables import records_table


from html import escape
import streamlit as st
from time import perf_counter_ns
from algorithms.sorting import METHODS, run


def measurements(rows, labels, key):
    # Retain the interactive grid, including CSV export, for wide layouts.
    with st.container(key=f"{key}_grid"):
        records_table(rows)
    title, *fields = labels
    cards = []
    for row in rows:
        values = "".join(
            f"<div><dt>{escape(labels[field])}</dt><dd>{escape(str(row[field]))}</dd></div>"
            for field in fields
        )
        cards.append(
            f"<section><strong>{escape(str(row[title]).title())}</strong>"
            f"<dl>{values}</dl></section>"
        )
    with st.container(key=f"{key}_cards"):
        st.html('<div class="measurements">' + "".join(cards) + "</div>")


@st.fragment
def compare():
    st.subheader("Sorting comparison")
    try:
        a = list(map(int, st.text_input("Integer keys", "14 9 31 9 2 17").split()))[
            :500
        ]
    except ValueError:
        st.error("Enter integers")
        return
    rows = []
    for name, (time, space, stable) in METHODS.items():
        start = perf_counter_ns()
        result, c, s = run(a, name)
        elapsed = perf_counter_ns() - start
        rows.append(
            dict(
                method=name,
                ns=elapsed,
                comparisons=c,
                swaps=s,
                stable=stable,
                worst=time,
                space=space,
            )
        )
    measurements(
        rows,
        {
            "method": "Method",
            "ns": "Time (ns)",
            "comparisons": "Comparisons",
            "swaps": "Swaps",
            "stable": "Stable",
            "worst": "Worst time",
            "space": "Extra space",
        },
        "sorts",
    )
    st.caption(
        "One instrumented run per method. Counts key comparisons and explicit exchanges, excluding writes and shifts. Space excludes the common input copy."
    )
    st.write("Sorted values")
    st.code("  ".join(map(str, result)) or "No numbers entered", wrap_lines=True)
