from components.displays import show_diagram
import streamlit as st
from time import perf_counter_ns
from data_structures.trees import Tree, expression, evaluate, Search, BTree
from visualizations.nodes import diagram


@st.fragment
def compare_trees(ids):
    kinds = ["BST", "AVL", "Splay", "RB", "(2,4)", "B-tree"]
    kind = st.selectbox("Search tree · RB denotes red-black", kinds)
    seed = st.text_input("Initial keys · space separated", " ".join(ids))
    state = st.session_state
    reset = st.button("Reset operations", icon=":material/refresh:")
    if state.get("seed") != seed or reset:
        state.seed, state.ops = seed, []
    key = st.text_input("Key", "S07", max_chars=100).strip()
    if len(seed.split()) > 500:
        st.warning("Only the first 500 starting keys are displayed.")
    with st.container(horizontal=True):
        for op in ["insert", "delete", "find"]:
            if st.button(op.title(), disabled=not key):
                if len(state.ops) >= 150:
                    st.warning("Reset operations to start another comparison.")
                else:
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
        known = set(seed.split()[:500])
        start = perf_counter_ns()
        for k in seed.split()[:500]:
            t.insert(k)
        result = None
        for op, k in state.ops:
            if op == "insert":
                exists = k in known
                known.add(k)
                t.insert(k)
                result = f"{k} already exists." if exists else f"Inserted {k}."
            elif op == "find":
                result = f"Found {k}." if t.find(k) else f"{k} was not found."
            else:
                known.discard(k)
                result = f"Deleted {k}." if t.delete(k) else f"{k} was not found."
        elapsed = perf_counter_ns() - start
        rows.append(
            dict(tree=name, keys=len(list(t)), events=len(t.events), ns=elapsed)
        )
        if name == kind:
            if result:
                st.info(result)
            if list(t):
                show_diagram(diagram(t.root, name == "RB"), key="search_tree")
                st.write("In order · " + " → ".join(list(t)))
            else:
                st.info("Empty tree. Insert a key to begin.")
            with st.expander(f"Balance events · {len(t.events)}"):
                if t.events:
                    st.dataframe(
                        [dict(action=a, key=str(k)) for a, k in t.events],
                        hide_index=True,
                    )
                else:
                    st.caption("No rotations or page repairs.")
    st.caption("Same keys and operations · single run including insertion and repairs")
    st.dataframe(rows)


def show(ids, codes):
    compare_trees(ids)
    st.subheader("Department hierarchy")
    root = Tree(
        "SMIU",
        Tree("Software Engineering", *(Tree(k) for k in codes)),
        Tree("Mathematics"),
    )
    show_diagram(diagram(root))
    with st.expander("Euler tour"):
        st.dataframe(
            [dict(event=e, node=n, depth=d) for e, n, d in root.tour()], hide_index=True
        )
    calculator()


@st.fragment
def calculator():
    st.subheader("Expression calculator")
    text = st.text_input("Arithmetic expression", "(12+8)*3", max_chars=100)
    try:
        t = expression(text)
        show_diagram(diagram(t), key="expression_tree")
        st.write("Postorder · " + " → ".join(map(str, t.traverse("post"))))
        st.success(f"Result · {evaluate(t)}")
    except (ValueError, SyntaxError, ArithmeticError, RecursionError) as e:
        st.error(str(e))
