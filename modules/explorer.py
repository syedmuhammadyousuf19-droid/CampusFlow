from utils.tracing import trace as capture
import inspect
import json
from collections.abc import Iterator, MutableMapping
from time import perf_counter_ns
import streamlit as st
from algorithms import basics as b, sorting as s, text as t, memory as m, graphs as g
from data_structures import sequences as q, trees as tr, priority as pq, maps
from modules.state import copies
from visualizations.nodes import diagram

# Each entry binds a callable, example arguments, complexity and permitted operations.
DEMOS = {}


def demo(name, fn, args, cost, ops=None):
    DEMOS[name] = fn, args, cost, ops


demo("Copy semantics", copies, [], "O(n) shallow, O(reachable objects) deep")
demo("Linear search", b.linear, [[4, 7, 2], 2], "O(n)")
demo("Factorial", b.factorial, [5], "O(n) calls")
demo("Iterative factorial", b.iterative, [5], "O(n) steps, O(1) frames")
demo("Binary search", b.binary, [[1, 4, 6, 8], 6], "O(log n) on ordered keys")
demo("Binary sum", b.split_sum, [[2, 3, 7, 4]], "O(n log n) including slices")
demo("Permutations", b.permutations, ["abc"], "O(n · n!) output")
demo("Directory traversal", b.directories, ["algorithms"], "O(entries + path lengths)")
demo("Fixed array", q.Fixed, [5], "O(1) per access", {"set": [2, 5], "get": [2]})
demo("Compact array", q.compact, [[2, 3, 7]], "O(n)")
demo(
    "Dynamic array",
    q.Dynamic,
    [[2, 3, 7]],
    "Amortized O(1) append, O(n) insert/delete",
    {"append": [8], "insert": [1, 4], "find": [4], "pop": [0]},
)
demo("Caesar cipher", q.caesar, ["Campus", 3], "O(n) character shifts")
demo("Stack", q.Stack, [[3, 5]], "Amortized O(1)", {"push": [9], "top": [], "pop": []})
demo(
    "Circular queue and deque",
    q.Ring,
    [[3, 5]],
    "Amortized O(1)",
    {"enqueue": [7, True], "dequeue": [False]},
)
for fn, x in [(q.tags, "<h1>Hi</h1>"), (q.balanced, "(x+[2])"), (q.reverse, "campus")]:
    demo(fn.__name__, fn, [x], "O(n)")
demo(
    "Linked stack and queue",
    q.Single,
    [],
    "O(1)",
    {"push": [3], "enqueue": [5], "pop": [], "dequeue": []},
)
demo(
    "Round robin",
    q.Circle,
    [],
    "O(1) add/rotate, O(n) remove",
    {"add": [1], "rotate": [], "remove": []},
)
demo(
    "Positional list and linked deque",
    q.Positions,
    [],
    "O(1) ends, O(n) access, O(n²) sort",
    {"append": [4], "prepend": [7], "access": [3], "sort": [], "pop": [False]},
)
demo("Array binary tree", tr.array_tree, [[1, 2, 3, 4, 5]], "O(n)")
demo("Expression tree", tr.expression, ["4*(3+2)"], "O(n)")
demo(
    "List priority queue",
    pq.ListPQ,
    [True],
    "O(n) insert or removal depending on order",
    {"add": [5], "pop": []},
)
demo(
    "Heap and locators",
    pq.Heap,
    [[5, 1, 9], False],
    "O(n) build, O(log n) update",
    {"add": [7], "change": [1, 0], "pop": []},
)
for name, cls, arg in [
    ("Pairs", maps.Pairs, [True]),
    ("Hash", maps.Hash, [True]),
    ("Skip", maps.Skip, []),
]:
    demo(
        name,
        cls,
        arg,
        {
            "Pairs": "O(log n) sorted lookup, O(n) edits",
            "Hash": "Expected O(1), worst O(n)",
            "Skip": "Expected O(log n) within level cap",
        }[name],
        {"put": ["id", 3], "get": ["id"], "delete": ["id"]},
    )
demo(
    "Set, bag and multimap",
    maps.Collection,
    ["bag"],
    "Expected O(1)",
    {"add": ["a", 1], "remove": ["a"]},
)
for kind in ["BST", "AVL", "RB", "Splay", "Multiway"]:
    demo(
        kind,
        tr.BTree if kind == "Multiway" else tr.Search,
        [2, 4] if kind == "Multiway" else [kind],
        {"BST": "O(h)", "Splay": "Amortized O(log n)"}.get(
            kind, "O(log n) for fixed degree"
        ),
        {"insert": [3], "find": [3], "delete": [3]},
    )
for name, (worst, space, stable) in s.METHODS.items():
    demo(
        name + " sort",
        s.run,
        [[4, 3, 2, 7, 1], name],
        f"Worst O({worst}), extra O({space})",
    )
demo("Quickselect", s.select, [[4, 3, 2, 7, 1], 2], "Expected O(n), worst O(n²)")
for fn in [t.brute, t.boyer, t.kmp]:
    demo(
        fn.__name__,
        fn,
        ["abracadabra", "cada"],
        "O(n+m)" if fn == t.kmp else "O(nm) worst",
    )
demo("Alignment", t.align, ["cat", "cart"], "O(nm) DP plus string construction")
demo("Matrix chain", t.chain, [[10, 20, 30, 5]], "O(n³)")
demo("Huffman", t.encode, ["banana"], "O(n + σ log σ + encoded length) expected")
demo("Decode", t.decode, ["0110", {"a": "0", "b": "1"}], "O(bits × max code length)")
demo(
    "Trie",
    t.Trie,
    [],
    "O(word length) insert",
    {"add": ["tree"], "complete": ["tr"], "compress": []},
)
demo("Suffix trie", t.suffix, ["banana"], "O(n²)")
demo(
    "Inverted index",
    t.index,
    [{"notice": "spring exams in spring"}],
    "Expected linear in text and postings",
)
demo(
    "Graph",
    g.Graph,
    [["A", "B", "C"], [["A", "B", 2], ["B", "C", 1]], False],
    "BFS/DFS/topological O(V+E), shortest/MST O((V+E) log(V+E)), closure O(V(V+E))",
    {
        "add": ["A", "C", 1],
        "remove": ["A", "B"],
        "bfs": ["A"],
        "dfs": ["A"],
        "closure": [],
        "topo": [],
        "cycle": [],
        "shortest": ["A", "C"],
        "forest": ["Prim"],
        "matrix": [],
        "lists": [],
        "edges": [],
    },
)
demo(
    "Disjoint sets",
    g.UnionFind,
    [[1, 2, 3]],
    "Amortized O(α(n))",
    {"union": [1, 2], "find": [2]},
)
demo("Cache", m.cache, ["ABACABA", 2, "LRU"], "O(n × frames) including snapshots")
demo("External merge", m.external, [[8, 7, 2, 1, 3], 2], "O(n log n), one file per run")


def view(obj):
    if isinstance(obj, Iterator):
        return [view(x) for x in obj]
    if isinstance(obj, (tr.Tree, tr.Node, tr.Page)):
        return [obj.key, [view(c) for c in obj.children]]
    if isinstance(obj, (tr.Search, tr.BTree)):
        return dict(keys=list(obj), events=obj.events)
    if isinstance(obj, q.Circle):
        if not obj.tail:
            return []
        node = obj.tail.next
        out = [node.value]
        while node != obj.tail:
            node = node.next
            out.append(node.value)
        return out
    if isinstance(obj, q.Positions):
        return dict(order=list(obj), frequency=obj.counts)
    if isinstance(obj, q.Node):
        return obj.value
    if isinstance(obj, (q.Single, q.Ring)):
        return list(obj)
    if isinstance(obj, (q.Fixed, q.Dynamic)):
        return vars(obj)
    if isinstance(obj, MutableMapping):
        return dict(obj)
    if isinstance(obj, maps.Collection):
        return dict(obj.map)
    if isinstance(obj, pq.Heap):
        return [x.key for x in obj.a]
    if isinstance(obj, pq.ListPQ):
        return obj.a
    if isinstance(obj, t.Trie):
        return {"end": obj.end, "edges": {k: view(v) for k, v in obj.edges.items()}}
    if isinstance(obj, (g.Graph, g.UnionFind)):
        return vars(obj)
    if isinstance(obj, tuple):
        return [view(v) for v in obj]
    if hasattr(obj, "tolist"):
        return obj.tolist()
    return obj


def execute(name, args, ops, seed=0):
    fn, _, _, allowed = DEMOS[name]
    if len(args) != len(DEMOS[name][1]):
        raise ValueError("Use the same number of arguments as the example")
    if fn == b.directories and args not in (
        ["algorithms"],
        ["data_structures"],
        ["data"],
    ):
        raise ValueError("Choose algorithms, data_structures or data")
    if fn == b.permutations and (type(args[0]) != str or len(args[0]) > 6):
        raise ValueError("Up to six letters")
    if fn in (b.factorial, b.iterative) and (
        type(args[0]) != int or not 0 <= args[0] <= 100
    ):
        raise ValueError("Choose 0–100")
    if fn == t.suffix and len(args[0]) > 50:
        raise ValueError("Up to 50 letters")
    if fn == t.chain and len(args[0]) > 40:
        raise ValueError("Up to 40 dimensions")
    if fn == t.align and max(map(len, args)) > 100:
        raise ValueError("Up to 100 characters")
    if fn == tr.expression and len(args[0]) > 100:
        raise ValueError("Expression too long")
    obj = fn(*args, seed=seed) if fn in (s.run, s.select) else fn(*args)
    steps = []
    for op, params in ops:
        if not allowed or op not in allowed or type(params) != list:
            raise ValueError("Unsupported operation")
        if op == "change":
            i, key = params
            value = obj.update(obj.a[i], key)
        elif op == "put":
            k, v = params
            obj[k] = v
            value = None
        elif op == "delete" and isinstance(obj, MutableMapping):
            del obj[params[0]]
            value = None
        else:
            value = getattr(obj, op)(*params)
        steps.append([op, view(value), str(view(obj))[:500]])
    return obj, view(obj), steps


def trace(name, args, ops, seed=0):
    return capture(lambda: execute(name, args, ops, seed))


def show():
    name = st.selectbox("Choose an implementation", list(DEMOS))
    fn, args, cost, allowed = DEMOS[name]
    st.info(cost)
    st.caption(
        "Edit JSON arguments in parameter order. Operations run from top to bottom. Use one entry per operation, repeating as needed."
    )
    if st.button("Reset demonstration"):
        st.session_state.pop("input_" + name, None)
        st.session_state.pop("ops_" + name, None)
    raw = st.text_area(
        "Arguments", json.dumps(args), key="input_" + name, max_chars=600
    )
    script = "[]"
    if allowed:
        st.write("Operation examples", allowed)
        example = list(allowed.items())[:1]
        script = st.text_area(
            "Operations", json.dumps(example), key="ops_" + name, max_chars=1200
        )
    with st.expander("Python source"):
        st.code(inspect.getsource(fn), language="python")
    try:
        args, ops = json.loads(raw), json.loads(script)
        if not isinstance(args, list) or not isinstance(ops, list):
            raise ValueError("Use JSON arrays")
        from random import SystemRandom

        seed = SystemRandom().randrange(2**32)
        start = perf_counter_ns()
        obj, result, steps = execute(name, args, ops, seed)
        elapsed = perf_counter_ns() - start
        st.caption(f"Untraced run including snapshots · {elapsed:,} ns")
        st.write("Result", result)
        if steps:
            st.dataframe(
                [dict(operation=o, returned=str(v), state=snap) for o, v, snap in steps]
            )
        if isinstance(obj, (tr.Search, tr.BTree, tr.Tree, pq.Heap)):
            root = (
                tr.array_tree(result)
                if isinstance(obj, pq.Heap)
                else getattr(obj, "root", obj)
            )
            st.plotly_chart(diagram(root, name == "RB"))
        if isinstance(obj, tr.Tree):
            st.write(
                "Preorder",
                list(obj.traverse()),
                "Inorder",
                list(obj.traverse("in")),
                "Postorder",
                list(obj.traverse("post")),
                "Breadth",
                list(obj.breadth()),
            )
        if isinstance(
            obj, (q.Single, q.Positions, q.Circle, q.Dynamic, q.Ring, q.Fixed)
        ):
            items = (
                obj.buffer
                if hasattr(obj, "buffer")
                else view(obj)
                if isinstance(obj, q.Circle)
                else list(obj)
            )
            sep = " ⇄ " if isinstance(obj, q.Positions) else " → "
            st.code(
                sep.join(f"[{x}]" for x in items)
                + (" ↻" if isinstance(obj, q.Circle) else "")
            )
        if isinstance(obj, g.Graph):
            from visualizations.nodes import graph_diagram

            st.plotly_chart(graph_diagram(obj))
        if isinstance(obj, maps.Hash):
            st.write("Load", obj.load, [bucket.a for bucket in obj.a])
        rows = trace(name, args, ops, seed)
        if rows:
            i = st.slider(
                "Execution event · replay capped at 350", 1, max(2, len(rows)), 1
            )
            row = rows[min(i, len(rows)) - 1]
            st.code(row["stack"] + "\n" + row["source"] + "\n" + row["variables"])
            st.dataframe(rows)
    except (
        ValueError,
        TypeError,
        LookupError,
        ArithmeticError,
        RecursionError,
        SyntaxError,
        AttributeError,
    ) as e:
        st.error(str(e))
