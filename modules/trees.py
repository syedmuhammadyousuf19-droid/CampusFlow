import streamlit as st
from time import perf_counter_ns
from data_structures.trees import Tree, expression, evaluate, Search, BTree
from visualizations.nodes import diagram


def show(ids, codes):
    kinds = ["BST", "AVL", "Splay", "RB", "(2,4)", "B-tree"]
    kind = st.selectbox("Search tree · RB denotes red-black", kinds)
    seed = st.text_input("Initial keys · space separated", " ".join(ids))
    state = st.session_state
    if state.get("seed") != seed or st.button("Reset operations"):
        state.seed, state.ops = seed, []
    key = st.text_input("Key", "S07")
    for col, op in zip(st.columns(3), ["insert", "delete", "find"]):
        if col.button(op.title()) and key:
            state.ops.append((op, key))
    rows = []
    for name in kinds:
        t = (
            BTree(3, 6)
            if name == "B-tree"
            else BTree()
            if name == "(2,4)"
            else Search(name)
        )
        start = perf_counter_ns()
        for k in seed.split()[:500]:
            t.insert(k)
        result = None
        for op, k in state.ops:
            result = getattr(t, op)(k)
        elapsed = perf_counter_ns() - start
        rows.append(
            dict(tree=name, keys=len(list(t)), events=len(t.events), ns=elapsed)
        )
        if name == kind:
            st.plotly_chart(diagram(t.root, name == "RB"))
            st.write("In order", list(t))
            if result is not None:
                st.write("Last result", result)
            st.write("Balance events", t.events)
    st.caption("Same keys and operations · single run including insertion and repairs")
    st.dataframe(rows)
    st.subheader("Department hierarchy")
    root = Tree(
        "SMIU",
        Tree("Software Engineering", *(Tree(k) for k in codes)),
        Tree("Mathematics"),
    )
    st.plotly_chart(diagram(root))
    st.write("Euler tour", list(root.tour()))
    text = st.text_input("Arithmetic expression", "(12+8)*3")
    try:
        t = expression(text)
        st.plotly_chart(diagram(t))
        st.write("Postorder", list(t.traverse("post")), "Result", evaluate(t))
    except (ValueError, SyntaxError, ArithmeticError, RecursionError) as e:
        st.error(str(e))
