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


def merit(db, d, ids, codes, save, student_label, course_label):
    if not ids or not codes:
        st.info("Add students and courses before entering marks.")
    if ids and codes:
        i = ids.index(st.selectbox("Student", ids, format_func=student_label))
        j = codes.index(st.selectbox("Course", codes, format_func=course_label))
        value = st.number_input(
            "Mark",
            0,
            100,
            db.marks[i][j],
            key=f"mark{i}-{j}-{st.session_state.get('revision', 0)}",
        )
        if st.button("Save mark", type="primary", disabled=value is None):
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
    if ids and codes and not scores:
        st.info("Save a mark to start the merit list.")
    if scores:
        st.subheader("Merit list")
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
    st.write("Sorted values")
    st.code("  ".join(map(str, result)) or "No numbers entered", wrap_lines=True)


def documents():
    docs = {
        "Registrar bulletin": "Registration for spring courses opens on Monday.",
        "Library notice": "The campus library offers a spring research workshop.",
        "SE202 course": "Data structures covers trees, graphs and algorithm analysis.",
        "Scholarships": "Merit applications close after spring registration.",
    }
    postings, freq, trie = index(docs)
    q = st.text_input("Word, prefix or phrase", "spring", max_chars=100).lower()
    q = q.strip()
    suggestions = list(trie.compress().complete(q)) if q else []
    if suggestions:
        st.caption("Suggestions · " + " · ".join(suggestions))
    if q in postings:
        st.caption(
            f"{freq[q]} exact word matches in " + ", ".join(dict.fromkeys(postings[q]))
        )
    method = st.selectbox(
        "Substring search",
        [brute, boyer, kmp],
        format_func=lambda f: {
            brute: "Brute force",
            boyer: "Boyer–Moore",
            kmp: "Knuth–Morris–Pratt",
        }[f],
    )
    found = False
    for title, text in docs.items():
        start = method(text.lower(), q)
        if start >= 0:
            found = True
            st.subheader(title)
            st.write(text)
            if q:
                st.caption(f"Match at offset {start}")
    if not found:
        st.info("No matches. Try a shorter phrase or clear the search.")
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
