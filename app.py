from components.records import table
from data_structures.sequences import Ring
from modules import explorer
from modules import planning
from modules import results
from data_structures.priority import Heap
from data_structures.maps import Hash
from modules import trees
import json
from pathlib import Path
import streamlit as st
import plotly.express as px
from modules.state import Campus
from data_structures.sequences import Circle
from algorithms.basics import growth, benchmark

st.set_page_config(page_title="CampusFlow", layout="wide", page_icon="🎓")
st.markdown(
    "<style>" + Path("assets/style.css").read_text() + "</style>",
    unsafe_allow_html=True,
)
state = st.session_state
if "campus" not in state:
    state.campus = Campus()
    state.staff = Circle()
    for name in ["Aisha", "Kamran", "Nadia"]:
        state.staff.add(name)
db = state.campus
pages = [
    "Dashboard",
    "Student Management",
    "Course Management",
    "Registration History",
    "Student Service Desk",
    "Algorithm Performance Analyzer",
]
pages += ["Scholarship Management", "Tree comparison"]
pages += ["Result and Merit Management", "University Document Search Engine"]
pages += [
    "Campus Route Planner",
    "Course Prerequisite Planner",
    "Memory Management Explorer",
]
pages += ["Data Structure Visualizer", "Textbook Coverage"]
with st.sidebar:
    st.title("◈ CampusFlow")
    st.caption("SMIU   /   SOFTWARE ENGINEERING")
    page = st.radio("Workspace", pages, label_visibility="collapsed")
    a, b = st.columns(2)
    if a.button("↶ Undo", disabled=not db.undo):
        db.restore()
        st.rerun()
    if b.button("↷ Redo", disabled=not db.redo):
        db.restore(True)
        st.rerun()
    st.download_button("Export JSON", json.dumps(db.snapshot()), "campus.json")
    with st.expander("Import session"):
        file = st.file_uploader("Campus JSON", type="json")
        if file and file.size > 2000000:
            st.error("Use a JSON file smaller than 2 MB.")
        elif file and st.button("Replace records"):
            try:
                db.save(json.loads(file.getvalue()))
                st.rerun()
            except (ValueError, RecursionError) as e:
                st.error(str(e))
    st.caption("Fictional data · Session only\n\nTheme in ⋮ → Settings")

d = db.snapshot()
ids = [s.code for s in db.students]
codes = [c.code for c in db.courses]
st.caption("ACADEMIC OPERATIONS    /    SEMESTER 03")
st.title(page)


def save():
    try:
        db.save(d)
        st.rerun()
    except ValueError as e:
        st.error(str(e))


if page == pages[0]:
    for col, k in zip(st.columns(4), ["students", "courses", "history", "tickets"]):
        col.metric(
            dict(history="Registrations", tickets="Open requests").get(k, k.title()),
            len(d[k]),
        )
    left, right = st.columns([3, 2])
    with left:
        st.subheader("Enrollment by course")
        if codes:
            fig = px.bar(
                x=codes,
                y=[sum(r[1] == c for r in db.history) for c in codes],
                labels={"x": "Course", "y": "Students"},
                color_discrete_sequence=["#6864ed"],
            )
            st.plotly_chart(fig.update_layout(height=320, margin=dict(t=12)))
    with right:
        st.subheader("Latest registrations")
        table(d["history"][::-1][:6], ["Student", "Course"])
    st.subheader("Service queue")
    table(d["tickets"], ["Student", "Request", "Priority"])
elif page in pages[1:3]:
    student = page == pages[1]
    k = "students" if student else "courses"
    keys = ids if student else codes
    with st.form(k):
        code = st.text_input("ID").strip()
        name = st.text_input("Name").strip()
        if st.form_submit_button("Add record"):
            d[k].append([code, name])
            if student:
                d["marks"].append([None] * len(codes))
            else:
                for row in d["marks"]:
                    row.append(None)
            save()
    table(d[k], ["ID", "Name"])
    if keys:
        key = st.selectbox("Lookup", keys)
        index = Hash(probe=student)
        for pos, item in enumerate(keys):
            index[item] = pos
        i = index[key]
        if st.button("View record"):
            db.recent.access(key)
            st.write((db.students if student else db.courses)[i].label())
        st.caption("Recent · " + " → ".join(list(db.recent)[:6]))
        new = st.text_input("Update name", d[k][i][1], key="rename:" + k + key)
        if st.button("Update"):
            d[k][i][1] = new.strip()
            save()
        if st.button("Delete record and related entries"):
            d[k].pop(i)
            d["history"] = [r for r in db.history if r[0 if student else 1] != key]
            if student:
                d["marks"].pop(i)
                d["tickets"] = [r for r in db.tickets if r[0] != key]
            else:
                for row in d["marks"]:
                    row.pop(i)
            save()
elif page == pages[3]:
    row = [st.selectbox("Student", ids), st.selectbox("Course", codes)]
    if st.button("Register", disabled=None in row):
        d["history"].append(row)
        save()
    if st.button("Withdraw", disabled=row not in d["history"]):
        d["history"].remove(row)
        save()
    table(list(db.history), ["Student", "Course"])
elif page == pages[4]:
    ticket = [
        st.selectbox("Student", ids),
        st.text_input("Request"),
        st.slider("Priority · 1 urgent", 1, 5),
    ]
    if st.button("Join queue", disabled=not ids):
        d["tickets"].append(ticket)
        save()
    table(list(db.tickets), ["Student", "Issue", "Priority"])
    if st.button("Serve FIFO", disabled=not db.tickets):
        queue = Ring(db.tickets)
        queue.dequeue()
        d["tickets"] = list(queue)
        st.toast("Assigned to " + state.staff.rotate())
        save()
    if st.button("Serve most urgent", disabled=not db.tickets):
        queue = Heap((row[2], i) for i, row in enumerate(db.tickets))
        d["tickets"].pop(queue.pop()[1])
        st.toast("Assigned to " + state.staff.rotate())
        save()
elif page == pages[5]:
    results.compare()
    n = st.slider("Linear search · input size", 1, 20000, 1000)
    st.dataframe(list(benchmark(n)))
    st.write(
        "100 trials per case. Average uses uniformly sampled hits. Best Θ(1), average and worst Θ(n). Auxiliary space Θ(1). Ω bounds from below, O from above and Θ from both sides."
    )
    st.info(
        "Invariant · Before index i, the prefix contains no match. A mismatch extends that prefix by one. Exhaustion therefore proves absence."
    )
    st.plotly_chart(
        px.line(
            [growth(i) for i in range(1, 31)],
            x=list(range(1, 31)),
            y=list(growth(1)),
            log_y=True,
            title="Growth models · theoretical units",
        )
    )
elif page == pages[6]:
    st.caption(
        "Fictional awards by average of recorded marks. Earlier records break ties."
    )
    count = st.number_input("Available awards", 1, 500, 2)
    h = Heap(maximum=True)
    for i, row in enumerate(db.marks):
        scores = [x for x in row if x is not None]
        if scores:
            h.add((sum(scores) / len(scores), -i))
    for rank in range(min(count, len(h))):
        score, i = h.pop()
        st.write(rank + 1, db.students[-i].label(), round(score, 2))
elif page == pages[7]:
    trees.show(ids, codes)
elif page == pages[8]:
    results.merit(db, d, ids, codes, save)
elif page == pages[9]:
    results.documents()
elif page == pages[10]:
    planning.routes()
elif page == pages[11]:
    planning.prerequisites(codes)
elif page == pages[12]:
    planning.memory(db)
elif page == pages[13]:
    explorer.show()
elif page == pages[14]:
    st.markdown(Path("COVERAGE.md").read_text())
    st.markdown(Path("documentation/THEORY.md").read_text())
