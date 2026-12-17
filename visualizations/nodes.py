import plotly.graph_objects as go


def diagram(root, rb=False):
    nodes, edges = [], []

    def visit(p, d):
        if not p:
            return None
        index = len(nodes)
        nodes.append(None)
        children = [visit(c, d + 1) for c in p.children]
        x = sum(children) / len(children) if children else len(nodes)
        if hasattr(p, "left") and len(children) == 1:
            x += 0.35 if p.left else -0.35
        nodes[index] = (x, -d, str(p.key), "#ef5675" if rb and p.red else "#5255be")
        edges.extend((x, -d, c, -d - 1) for c in children)
        return x

    visit(root, 0)
    return network(nodes, edges)


def network(nodes, edges):
    fig = go.Figure()
    fig.add_scatter(
        x=[v for a, b, c, d in edges for v in (a, c, None)],
        y=[v for a, b, c, d in edges for v in (b, d, None)],
        mode="lines",
        line_color="#97a4cc",
        hoverinfo="skip",
    )
    if nodes:
        x, y, names, colors = zip(*nodes)
        fig.add_scatter(
            x=x,
            y=y,
            text=names,
            mode="markers+text",
            textposition="top center",
            marker=dict(size=17, color=colors),
        )
    return fig.update_layout(
        showlegend=False,
        xaxis_visible=False,
        yaxis_visible=False,
        margin=dict(t=35, b=20, l=30, r=30),
        height=390,
    )


def graph_diagram(graph):
    from math import sin, cos, tau

    pos = {
        v: (cos(tau * i / len(graph.adj)), sin(tau * i / len(graph.adj)))
        for i, v in enumerate(graph.adj)
    }
    fig = network(
        [(*xy, str(k), "#6565ed") for k, xy in pos.items()],
        [(*pos[a], *pos[b]) for a, b, _ in graph.edges()],
    )
    for a, b, w in graph.edges():
        x, y = pos[a]
        u, v = pos[b]
        fig.add_annotation(x=(x + u) / 2, y=(y + v) / 2, text=str(w), showarrow=False)
        if graph.directed:
            fig.add_annotation(
                x=u, y=v, ax=x, ay=y, axref="x", ayref="y", arrowhead=3, standoff=10
            )
    return fig
