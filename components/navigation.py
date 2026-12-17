import streamlit as st

GROUPS = {
    "Overview": [(0, "Dashboard", "space_dashboard")],
    "Academics": [
        (1, "Students", "school"),
        (2, "Courses", "menu_book"),
        (3, "Registrations", "how_to_reg"),
        (8, "Results & merit", "leaderboard"),
        (6, "Scholarships", "workspace_premium"),
        (11, "Prerequisites", "account_tree"),
    ],
    "Campus services": [
        (4, "Service desk", "support_agent"),
        (10, "Campus routes", "map"),
        (9, "Documents", "search"),
    ],
    "DSA learning": [
        (13, "Visualizer", "hub"),
        (7, "Compare trees", "park"),
        (5, "Performance", "speed"),
        (12, "Memory", "memory"),
        (14, "Textbook guide", "auto_stories"),
    ],
}


def navigate(i):
    st.session_state.current = i
    st.session_state.pop("confirm", None)


def sidebar():
    current = st.session_state.setdefault("current", 0)
    st.markdown('<div class="brand">◈ &nbsp;CampusFlow</div>', unsafe_allow_html=True)
    for group, links in GROUPS.items():
        st.markdown(f'<div class="group">{group}</div>', unsafe_allow_html=True)
        for i, title, icon in links:
            st.button(
                title,
                icon=f":material/{icon}:",
                key=f"nav{i}",
                width="stretch",
                type="primary" if i == current else "tertiary",
                on_click=navigate,
                args=(i,),
            )
            if i == current:
                active = group, title
    return current, active
