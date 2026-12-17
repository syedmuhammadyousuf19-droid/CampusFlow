import streamlit as st
import plotly.graph_objects as go
from algorithms.graphs import Graph
from algorithms.memory import measure, cache, external
from data_structures.trees import BTree
from visualizations.nodes import network, diagram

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


def routes():
    start = st.selectbox("From", LOCATIONS.keys())
    end = st.selectbox("To", LOCATIONS.keys(), 2)
    closed = st.multiselect(
        "Close paths by number", range(len(ROADS)), format_func=lambda i: str(ROADS[i])
    )
    g = Graph(LOCATIONS, [e for i, e in enumerate(ROADS) if i not in closed])
    dist, path = g.shortest(start, end)
    mode = st.radio("Highlight", ["Shortest route", "Prim", "Kruskal"], horizontal=True)
    if mode == "Shortest route":
        selected = list(zip(path, path[1:]))
        st.write(f"{dist} min · " + " → ".join(path) if path else "Unreachable")
    else:
        forest = g.forest(mode)
        selected = [(a, b) for a, b, w in forest]
        st.write(
            "Minimum network cost (minutes as proxy)",
            sum(w for a, b, w in forest),
            forest,
        )
        if len(forest) < len(LOCATIONS) - 1:
            st.warning("Disconnected campus · showing a spanning forest")
    nodes = [(x, y, k, "#635aec") for k, (x, y) in LOCATIONS.items()]
    fig = network(nodes, [(*LOCATIONS[a], *LOCATIONS[b]) for a, b, w in g.edges()])
    for a, b, w in g.edges():
        x, y = LOCATIONS[a]
        u, v = LOCATIONS[b]
        fig.add_annotation(
            x=(x + u) / 2,
            y=(y + v) / 2,
            text=str(w),
            showarrow=False,
            bgcolor="#222955",
            font_color="white",
        )
        if (a, b) in selected or (b, a) in selected:
            fig.add_scatter(
                x=[x, u], y=[y, v], mode="lines", line=dict(color="#12bcab", width=5)
            )
    st.plotly_chart(fig)
    st.write("BFS", list(g.bfs(start)), "DFS", list(g.dfs(start)))
    with st.expander("Representations"):
        st.write(list(g.edges()), g.lists(), g.adj, g.matrix())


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
    st.write("Reachable courses including self", g.closure())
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
    st.plotly_chart(fig.update_layout(xaxis_visible=False, yaxis_visible=False))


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
    st.dataframe(rows)
    st.subheader("Academic index · B-tree in RAM")
    tree = BTree(3, 6)
    for s in db.students:
        tree.insert(s.code)
    st.plotly_chart(diagram(tree.root))
    key = st.text_input("Find student ID", "S01")
    st.write("Indexed", tree.find(key))
    st.subheader("External sort · temporary files")
    try:
        values = list(
            map(int, st.text_input("Run input", "8 2 1 4 9 6 7 3 0 2 4 5").split())
        )
        st.write(list(external(values[:500], size)))
    except ValueError as e:
        st.error(str(e))
