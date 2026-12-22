"""Readable HTML by default, with Streamlit's full grid available on demand."""

from html import escape

import streamlit as st


def cell(value):
    if value is None:
        return "—"
    if isinstance(value, float):
        return f"{value:,.2f}"
    return escape(str(value))


def table_html(records, *, highlight=None):
    columns = list(records[0])
    headers = "".join(f'<th scope="col">{escape(str(k))}</th>' for k in columns)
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
    return (
        '<div class="cf-table" role="region" aria-label="Results table" tabindex="0">'
        f"<table><thead><tr>{headers}</tr></thead><tbody>"
        + "".join(rows)
        + "</tbody></table></div>"
    )


def records_table(records, *, highlight=None):
    if not records:
        st.info("No records yet.")
        return
    # Limit the number of DOM cells for large imported marks matrices.
    limit = max(1, min(500, 5000 // len(records[0])))
    st.html(table_html(records[:limit], highlight=highlight))
    if len(records) > limit:
        st.caption(
            f"Showing {limit} of {len(records)} rows. Open Table tools for the full dataset."
        )
    with st.expander("Table tools · sort, search and download"):
        st.dataframe(records, hide_index=True)


def table(rows, columns, *, highlight=None):
    records = [dict(zip(columns, row)) for row in rows]
    records_table(records, highlight=highlight)
