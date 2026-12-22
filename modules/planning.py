from components.tables import records_table
from components.displays import show_diagram
import streamlit as st
import plotly.graph_objects as go
from algorithms.graphs import Graph
from algorithms.memory import measure, cache, external
from data_structures.trees import BTree
from visualizations.nodes import diagram

LOCATIONS = {
    "Gate": (0, 1),
    "Library": (2, 2),
    "Engineering": (4, 2),
    "Cafe": (2, 0),
    "Auditorium": (5, 0),
    "Garden": (3, 1),
}
ROADS = [
    ("Gate", "Library", 4),
    ("Gate", "Cafe", 3),
    ("Library", "Engineering", 5),
    ("Cafe", "Garden", 2),
    ("Garden", "Engineering", 2),
    ("Garden", "Library", 3),
    ("Cafe", "Auditorium", 6),
    ("Engineering", "Auditorium", 3),
]


def route_map(graph, selected):
    # Only fixed campus labels and numerical edge weights enter this SVG.
    positions = {
        "Gate": (56, 182),
        "Library": (167, 73),
        "Engineering": (409, 73),
        "Cafe": (167, 291),
        "Garden": (284, 182),
        "Auditorium": (435, 291),
    }
    paths = {frozenset(pair) for pair in selected}
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 520 355" width="100%" role="img" aria-label="Campus paths in walking minutes" style="display:block;max-width:740px;margin:auto;font:600 17px sans-serif;text-anchor:middle">',
        '<rect width="520" height="355" rx="22" fill="#eef3fc"/>',
        '<path d="M0 90 Q130 125 100 0 H0Z M520 135 Q360 170 520 235Z M0 265 Q100 250 85 355 H0Z" fill="#d4eee5"/>',
    ]
    for a, b, w in graph.edges():
        x, y = positions[a]
        u, v = positions[b]
        on = frozenset((a, b)) in paths
        color = "#00855d" if on else "#a1b3ce"
        parts.append(
            f'<path d="M{x} {y} L{u} {v}" stroke="{color}" stroke-width="{8 if on else 4}"/>'
        )
        parts.append(
            f'<g transform="translate({(x + u) / 2} {(y + v) / 2})"><circle r="14" fill="{"#007954" if on else "#fff"}"/><text y="6" fill="{"white" if on else "#344360"}">{w}</text></g>'
        )
    for name, (x, y) in positions.items():
        fill = "#00855d" if any(name in p for p in paths) else "#5056be"
        offset = -31 if y < 100 else 39
        parts.append(
            f'<g transform="translate({x} {y})"><circle r="23" fill="white"/><circle r="20" fill="{fill}"/>'
        )
        if name == "Garden":
            parts.append('<path d="M0 -14 L-11 6 H-2 V13 H2 V6 H11Z" fill="white"/>')
        else:
            parts.append(
                '<path d="M-13 -4 L0 -12 L13 -4Z M-12 8 H12 V11 H-12Z" fill="white"/><path d="M-8 -2V6 M0 -2V6 M8 -2V6" stroke="white" stroke-width="3"/>'
            )
        parts.append(
            f'<text y="{offset}" fill="#172949" stroke="#eef3fc" stroke-width="5" paint-order="stroke">{name}</text></g>'
        )
    return "".join(parts) + "</svg>"


def reset_routes():
    for key in ("origin", "destination", "closed", "route_mode"):
        st.session_state.pop(key, None)


@st.fragment
def routes():
    with st.container(key="endpoints"):
        left, right = st.columns(2)
        start = left.selectbox("From", list(LOCATIONS), key="origin")
        end = right.selectbox("To", list(LOCATIONS), 2, key="destination")
    with st.container(horizontal=True, vertical_alignment="center"):
        mode = st.radio(
            "Plan",
            ["Shortest route", "Prim", "Kruskal"],
            horizontal=True,
            key="route_mode",
            label_visibility="collapsed",
        )
    # Reserve space above the optional controls so the map is visible first.
    output = st.container()
    st.button("Reset map", icon=":material/refresh:", on_click=reset_routes)
    with st.expander("Path closures"):
        closed = st.multiselect(
            "Unavailable paths",
            range(len(ROADS)),
            format_func=lambda i: " ↔ ".join(ROADS[i][:2]),
            key="closed",
        )
    g = Graph(LOCATIONS, [e for i, e in enumerate(ROADS) if i not in closed])
    with output:
        if mode == "Shortest route":
            minutes, path = g.shortest(start, end)
            selected = list(zip(path, path[1:]))
            if path:
                st.success(f"**{minutes} min walk**  ·  " + " → ".join(path))
            else:
                st.warning("No route available. Reopen a path or reset the map.")
        else:
            forest = g.forest(mode)
            selected = [(a, b) for a, b, w in forest]
            st.info(
                f"{mode} · Minimum network cost of {sum(w for a, b, w in forest)} walking minutes"
            )
            if len(forest) < len(LOCATIONS) - 1:
                st.warning("Disconnected campus · showing a spanning forest")
        with st.container(horizontal_alignment="center"):
            st.image(route_map(g, selected), width=740)
        st.caption(
            "Green shows the selected paths. Numbers are walking times in minutes. Map is schematic."
        )
    with st.expander("Explore the graph algorithms"):
        st.write("BFS", " → ".join(g.bfs(start)))
        st.write("DFS", " → ".join(g.dfs(start)))
        if mode != "Shortest route":
            st.write(forest)
        st.write(list(g.edges()), g.lists(), g.adj, g.matrix())


@st.fragment
def prerequisites(codes):
    if not codes:
        st.info("Add courses first")
        return
    choices = (
        [(a, b) for a in codes for b in codes if a != b] if len(codes) <= 50 else []
    )
    default = [
        e
        for e in [("SE101", "SE202"), ("SE202", "SE301"), ("MA101", "SE301")]
        if e in choices
    ]
    if not choices and len(codes) > 50:
        st.warning("Interactive planner displays up to 50 courses.")
        return
    edges = st.multiselect(
        "Prerequisite → course", choices, default, format_func=lambda e: " → ".join(e)
    )
    g = Graph(codes, edges, True)
    if g.cycle():
        st.error("Cycle detected. Remove a dependency to enable ordering.")
    else:
        st.success("Valid order · " + " → ".join(g.topo()))

    fig = go.Figure()
    pos = {k: (i, i % 2) for i, k in enumerate(codes)}
    fig.add_scatter(
        x=list(range(len(codes))),
        y=[y for x, y in pos.values()],
        text=codes,
        mode="markers+text",
        textposition="top center",
        marker_size=16,
    )
    for a, b in edges:
        x, y = pos[a]
        u, v = pos[b]
        fig.add_annotation(
            x=u,
            y=v,
            ax=x,
            ay=y,
            axref="x",
            ayref="y",
            arrowhead=3,
            arrowsize=2,
            standoff=9,
        )
    show_diagram(
        fig.update_layout(
            xaxis_visible=False,
            yaxis_visible=False,
            height=320,
            margin=dict(t=35, b=20, l=35, r=35),
        )
    )
    with st.expander("Reachable courses including self"):
        for course, targets in g.closure().items():
            st.write(course + " · " + ", ".join(targets))


def memory(db):
    st.subheader("Measured in this Python process")
    n = st.slider("Allocated integers", 1, 10000, 250)
    if st.button("Allocate and collect"):
        st.write(measure(n))
    st.caption(
        "Shallow size excludes referenced integers. Collection counts can include unrelated objects."
    )
    st.subheader("Simulated cache")
    st.write(
        "Registers → CPU caches → RAM → storage. Larger, slower levels supply blocks on misses."
    )
    requests = st.text_input("Page references", "A B A C D A B A").split()
    size = st.slider("Frames", 1, 10, 3)
    policy = st.radio("Eviction", ["FIFO", "LRU", "LFU"], horizontal=True)
    rows = list(cache(requests, size, policy))
    hits = sum(r["hit"] for r in rows)
    st.write(f"{hits} hits · {len(rows) - hits} misses")
    records_table(rows)
    st.subheader("Academic index · B-tree in RAM")
    tree = BTree(3, 6)
    for s in db.students:
        tree.insert(s.code)
    show_diagram(diagram(tree.root))
    key = st.text_input("Find student ID", "S01")
    if tree.find(key.strip()):
        st.success("Student ID found in the index.")
    else:
        st.info("Student ID not found.")
    st.subheader("External sort · temporary files")
    try:
        values = list(
            map(int, st.text_input("Run input", "8 2 1 4 9 6 7 3 0 2 4 5").split())
        )
        st.code(
            "  ".join(map(str, external(values[:500], size))) or "No numbers entered",
            wrap_lines=True,
        )
    except ValueError as e:
        st.error(str(e))
