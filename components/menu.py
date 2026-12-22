import streamlit as st

GROUPS = {
    "Overview": [(0, "Dashboard", "space_dashboard")],
    "Academics": [
        (1, "Students", "school"),
        (2, "Courses", "menu_book"),
        (3, "Registrations", "how_to_reg"),
        (8, "Results & merit", "leaderboard"),
        (6, "Scholarships", "workspace_premium"),
        (15, "Fees & vouchers", "receipt_long"),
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


PAGES = {i: (group, title) for group, links in GROUPS.items() for i, title, _ in links}


def navigate(i):
    st.session_state.current = i
    st.session_state.pop("confirm", None)
    if st.session_state.get("jump") != i:
        st.session_state.jump = i


def jump():
    navigate(st.session_state.jump)


def mobile_picker():
    with st.container(key="mobile_picker"):
        if st.session_state.current == 5:
            st.html('<span class="cf-pin-picker" hidden></span>')
        st.selectbox(
            "Go to page",
            list(PAGES),
            key="jump",
            format_func=lambda i: PAGES[i][1],
            icon=":material/apps:",
            label_visibility="collapsed",
            on_change=jump,
            filter_mode=None,
        )


def sidebar():
    current = st.session_state.setdefault("current", 0)
    st.markdown('<div class="brand">◈ &nbsp;CampusFlow</div>', unsafe_allow_html=True)
    with st.container(key="navigation"):
        for group, links in GROUPS.items():
            section = (
                st.container()
                if group == "Overview"
                else st.expander(
                    group, expanded=group == PAGES[current][0], key="section_" + group
                )
            )
            with section:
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
    return current, PAGES[current]
