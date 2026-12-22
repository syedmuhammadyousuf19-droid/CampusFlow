"""Accessible record lists with client-side filtering and ordering."""

import csv
from io import StringIO

from html import escape

import streamlit as st


def cell(value):
    if value is None:
        return "—"
    if isinstance(value, float):
        return f"{value:,.2f}"
    return escape(str(value))


def table_html(records, *, highlight=None, label="records"):
    columns = list(records[0])
    headers = "".join(
        f'<th scope="col" aria-sort="none"><button type="button" title="Sort by {escape(str(k))}">{escape(str(k))}</button></th>'
        for k in columns
    )
    rows = []
    for record in records:
        fresh = highlight is not None and record.get("ID") == highlight
        cells = []
        for column in columns:
            value = record.get(column)
            content = cell(value)
            if fresh and column == "Status":
                content = '<span class="cf-new">New</span>'
            numeric = ' class="cf-number"' if type(value) in (int, float) else ""
            cells.append(f"<td{numeric}>{content}</td>")
        style = ' class="cf-fresh"' if fresh else ""
        rows.append(f"<tr{style}>" + "".join(cells) + "</tr>")
    prompt = (
        "Search by ID or name"
        if label in ("students", "courses")
        else "Search this list"
    )
    return (
        '<section class="cf-list">'
        '<div class="cf-search">'
        '<span class="cf-lens" aria-hidden="true"></span>'
        f'<input type="text" inputmode="search" autocomplete="off" aria-label="Search {escape(label)}" placeholder="{prompt}">'
        '<button type="button" hidden>Clear</button></div>'
        '<div class="cf-count" role="status"></div>'
        '<div class="cf-table" role="region" aria-label="Results table" tabindex="0">'
        f"<table><thead><tr>{headers}</tr></thead><tbody>"
        + "".join(rows)
        + "</tbody></table></div></section>"
    )


def records_table(records, *, highlight=None, label="records"):
    if not records:
        st.info("No records yet.")
        return
    # Virtualize unusually large matrices instead of mounting thousands of cells.
    if len(records) * len(records[0]) > 5000:
        st.dataframe(records, hide_index=True)
        return
    st.html(table_html(records, highlight=highlight, label=label))
    output = StringIO()
    writer = csv.DictWriter(output, fieldnames=list(records[0]))
    writer.writeheader()
    writer.writerows(records)
    st.download_button(
        "Download all (CSV)",
        output.getvalue().encode("utf-8-sig"),
        f"{label}.csv",
        "text/csv",
        icon=":material/download:",
        type="tertiary",
        on_click="ignore",
        key=f"export-{label}-{tuple(records[0])}",
    )


def table(rows, columns, *, highlight=None, label="records"):
    records = [dict(zip(columns, row)) for row in rows]
    records_table(records, highlight=highlight, label=label)
