import streamlit as st
from time import perf_counter_ns
from algorithms.sorting import METHODS, run, select
from algorithms.text import (
    index,
    encode,
    decode,
    brute,
    boyer,
    kmp,
    align,
    chain,
    suffix,
)


def merit(db, d, ids, codes, save):
    if ids and codes:
        i = ids.index(st.selectbox("Student", ids))
        j = codes.index(st.selectbox("Course", codes))
        value = st.number_input(
            "Mark",
            0,
            100,
            db.marks[i][j],
            key=f"mark{i}-{j}-{st.session_state.get('revision', 0)}",
        )
        if st.button("Save mark"):
            d["marks"][i][j] = value
            save(f"Marks saved for {ids[i]} in {codes[j]}.")
        st.dataframe(
            [
                dict(zip(["Student ID"] + codes, [sid] + row))
                for sid, row in zip(ids, db.marks)
            ]
        )
    scores = []
    for i, row in enumerate(db.marks):
        marks = [x for x in row if x is not None]
        if marks:
            scores.append((-sum(marks) / len(marks), i))
    if scores:
        method = st.selectbox("Rank by average", list(METHODS)[:7])
        order, _, _ = run(scores, method)
        st.dataframe(
            [
                dict(rank=r + 1, student=ids[i], average=-v)
                for r, (v, i) in enumerate(order)
            ]
        )
        k = st.number_input("Find rank by Quickselect", 1, len(scores), 1)
        v, i = select(scores, k - 1)
        st.success(f"{ids[i]} · {-v:.2f}")


def compare():
    st.subheader("Sorting comparison")
    try:
        a = list(map(int, st.text_input("Integer keys", "14 9 31 9 2 17").split()))[
            :500
        ]
    except ValueError:
        st.error("Enter integers")
        return
    rows = []
    for name, (time, space, stable) in METHODS.items():
        start = perf_counter_ns()
        result, c, s = run(a, name)
        elapsed = perf_counter_ns() - start
        rows.append(
            dict(
                method=name,
                ns=elapsed,
                comparisons=c,
                swaps=s,
                stable=stable,
                worst=time,
                space=space,
            )
        )
    st.dataframe(rows)
    st.caption(
        "One instrumented run per method. Counts key comparisons and explicit exchanges, excluding writes and shifts. Space excludes the common input copy."
    )
    st.write(result)


def documents():
    docs = {
        "Registrar bulletin": "Registration for spring courses opens on Monday.",
        "Library notice": "The campus library offers a spring research workshop.",
        "SE202 course": "Data structures covers trees, graphs and algorithm analysis.",
        "Scholarships": "Merit applications close after spring registration.",
    }
    postings, freq, trie = index(docs)
    q = st.text_input("Word, prefix or phrase", "spring", max_chars=100).lower()
    st.write("Autocomplete", list(trie.compress().complete(q)))
    st.write(
        "Exact word occurrences",
        freq.get(q, 0),
        list(dict.fromkeys(postings.get(q, []))),
    )
    method = st.selectbox(
        "Substring search", [brute, boyer, kmp], format_func=lambda f: f.__name__
    )
    for title, text in docs.items():
        start = method(text.lower(), q)
        if start >= 0:
            st.subheader(title)
            st.write(text)
            st.caption(f"Match at offset {start}")
    with st.expander("Text algorithms"):
        s = st.text_input("Text to compress", "campus campus", max_chars=150)
        bits, codes = encode(s)
        st.write(
            "Greedy Huffman coding · merge two lightest subtrees repeatedly",
            codes,
            bits,
            decode(bits, codes),
        )
        st.write("Suffix matches", list(suffix(s).complete(q)))
        st.write("Edit distance and global alignment", align(s, q))
        try:
            st.write(
                "Minimum scalar products",
                chain(
                    list(
                        map(
                            int,
                            st.text_input("Matrix dimensions", "10 30 5 60").split(),
                        )
                    )[:50]
                ),
            )
        except ValueError as e:
            st.error(str(e))
