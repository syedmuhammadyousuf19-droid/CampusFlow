import streamlit as st


def table(rows, columns):
    if rows:
        st.dataframe([dict(zip(columns, r)) for r in rows], hide_index=True)
    else:
        st.info("No records yet.")


def show_diagram(fig, **kwargs):
    """Keep diagram labels visible on touch screens and allow page scrolling."""
    fig.update_layout(dragmode=False)
    fig.update_xaxes(fixedrange=True)
    fig.update_yaxes(fixedrange=True)
    st.plotly_chart(
        fig,
        config={"displayModeBar": False, "scrollZoom": False, "doubleClick": False},
        **kwargs,
    )
