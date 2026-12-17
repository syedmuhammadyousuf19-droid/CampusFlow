import streamlit as st


def table(rows, columns):
    if rows:
        st.dataframe([dict(zip(columns, r)) for r in rows], hide_index=True)
    else:
        st.info("No records yet.")
