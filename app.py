from components.performance import measurements, compare
from components.menu import sidebar, navigate, mobile_picker
from components.tables import table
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
from components.autosave import sync
from data_structures.sequences import Circle
from algorithms.basics import growth, benchmark

st.set_page_config(page_title="CampusFlow", layout="wide", page_icon="🎓")
st.markdown(
    "<style>" + Path("assets/style.css").read_text() + "</style>",
    unsafe_allow_html=True,
)
# Only this local static asset is allowed to run JavaScript.
st.html(Path("assets/navigation.html"), unsafe_allow_javascript=True)
state = st.session_state
if "campus" not in state:
    state.campus = Campus()
if "staff" not in state:
    state.staff = Circle()
    for name in ["Aisha", "Kamran", "Nadia"]:
        state.staff.add(name)
storage_status = sync()
db = state.campus


def changed(message, highlight=None):
    state.notice = message
    state.highlight = highlight
    state.revision = state.get("revision", 0) + 1
    state.pop("confirm", None)
    st.rerun()


def restore(forward):
    try:
        db.restore(forward)
    except ValueError as exc:
        st.error(str(exc))
        st.stop()


with st.sidebar:
    page, (group, title) = sidebar()
    st.caption("SESSION TOOLS")
    with st.container(horizontal=True, gap="small", key="history_tools"):
        if st.button(
            "Undo", icon=":material/undo:", disabled=not db.undo, width="stretch"
        ):
            restore(False)
            changed("Last change undone.")
        if st.button(
            "Redo", icon=":material/redo:", disabled=not db.redo, width="stretch"
        ):
            restore(True)
            changed("Change reapplied.")
    d = db.snapshot()
    st.download_button(
        "Export session",
        json.dumps(d),
        "campus.json",
        mime="application/json",
        on_click="ignore",
        icon=":material/download:",
        width="stretch",
    )
    with st.expander("Import session"):
        file = st.file_uploader("Campus JSON", type="json")
        if file and file.size > 2000000:
            st.error("Use a JSON file smaller than 2 MB.")
        elif file and st.button("Replace records"):
            try:
                db.save(json.loads(file.getvalue()))
                changed("Campus records imported.")
            except (ValueError, RecursionError) as e:
                st.error(str(e))
    with st.expander("Reset demo"):
        st.caption(
            "Replace this browser’s records with the fictional sample. Export first to keep a backup."
        )
        if st.button("Restore sample records"):
            db.save(Campus().snapshot())
            changed("Sample restored. Use Undo to reverse this change.")
    st.caption(storage_status)
    st.caption("Use Export session for backups or another device.")

ids = [s.code for s in db.students]
codes = [c.code for c in db.courses]
revision = state.get("revision", 0)
students = dict(d["students"])
courses = dict(d["courses"])


def student_label(code):
    return f"{code} · {students[code]}"


def course_label(code):
    return f"{code} · {courses[code]}"


def cancel_confirmation():
    state.pop("confirm", None)


mobile_picker()
st.html(f'<div class="cf-path">CampusFlow <span>/</span> {group}</div>')
st.title(title)
if page in (0, 1, 2, 15):
    st.caption(storage_status)
highlight = state.pop("highlight", None)
if "notice" in state:
    message = state.pop("notice")
    st.success(message, icon="✅")
    st.toast(message, icon="✅")


def save(message, highlight=None):
    try:
        db.save(d)
    except ValueError as e:
        st.error(str(e))
        return
    changed(message, highlight)


def confirm(action, label, warning):
    if state.get("confirm") != action:
        if st.button(label, icon=":material/delete_outline:"):
            state.confirm = action
            st.rerun()
        return False
    st.warning(warning)
    with st.container(horizontal=True):
        if st.button("Cancel"):
            state.pop("confirm")
            st.rerun()
        return st.button("Confirm " + label.lower(), type="primary")


@st.cache_data(show_spinner=False)
def growth_chart():
    st.subheader("Growth models")
    st.plotly_chart(
        px.line(
            [growth(i) for i in range(1, 31)],
            x=list(range(1, 31)),
            y=list(growth(1)),
            log_y=True,
            labels={"x": "Input size", "value": "Theoretical units"},
        ).update_layout(legend_orientation="h", margin=dict(l=5, r=5, t=10)),
        config={"displayModeBar": False, "scrollZoom": False, "staticPlot": True},
    )


@st.fragment
def search_trials():
    n = st.slider("Linear search · input size", 1, 20000, 1000)
    measurements(
        list(benchmark(n)),
        {"case": "Case", "comparisons": "Comparisons", "mean_ns": "Mean time (ns)"},
        "linear",
    )
    st.write(
        "100 trials per case. Average uses uniformly sampled hits. Best Θ(1), average and worst Θ(n). Auxiliary space Θ(1). Ω bounds from below, O from above and Θ from both sides."
    )
    st.info(
        "Invariant · Before index i, the prefix contains no match. A mismatch extends that prefix by one. Exhaustion therefore proves absence."
    )


@st.fragment
def chapter_summary(coverage):
    chapter = st.selectbox(
        "Chapter", range(1, 16), format_func=lambda n: f"Chapter {n}"
    )
    for line in coverage.splitlines():
        if line.startswith(f"| {chapter}."):
            section, concept, source, feature, status = line.strip("|").split("|")
            with st.container(border=True):
                st.subheader(feature.strip())
                st.write(concept.strip())
                st.caption(f"Sections {section.strip()} · {source.strip()}")
                st.caption(status.strip())


if page == 0:
    metrics = [
        ("Students", "students", "#5162cf"),
        ("Courses", "courses", "#0ba996"),
        ("Registrations", "history", "#4388ec"),
        ("Open requests", "tickets", "#ef9744"),
    ]
    cards = "".join(
        f'<div class="stat" style="--dot:{color};--tint:{color}19"><span><i></i>{label}</span><b aria-label="{len(d[k])}" data-total="{len(d[k])}">{len(d[k])}</b></div>'
        for label, k, color in metrics
    )
    st.html('<div class="stats">' + cards + "</div>")
    with st.container(horizontal=True):
        for n, label, icon in [
            (1, "Students", "school"),
            (2, "Courses", "menu_book"),
            (10, "Campus routes", "map"),
        ]:
            st.button(
                label,
                icon=f":material/{icon}:",
                key=f"open{n}",
                on_click=navigate,
                args=(n,),
            )
    if d["vouchers"]:
        from modules.fees import balance

        due = sum(balance(v) for v in d["vouchers"])
        paid = sum(x for v in d["vouchers"] for _, x in v["payments"])
        st.subheader("Semester fees")
        st.progress(
            paid / (paid + due or 1),
            text=f"Rs. {paid:,} collected · Rs. {due:,} outstanding",
        )
        st.button("Fees & vouchers", key="open15", on_click=navigate, args=(15,))
    with st.container(key="enrollment"):
        left, right = st.columns([3, 2])
        with left:
            st.subheader("Enrollment by course")
            if codes:
                fig = px.bar(
                    x=codes,
                    y=[sum(r[1] == c for r in db.history) for c in codes],
                    labels={"x": "Course", "y": "Students"},
                    color_discrete_sequence=["#087e80"],
                )
                st.plotly_chart(
                    fig.update_layout(
                        height=300, margin=dict(t=12), bargap=0.45, barcornerradius=8
                    ).update_yaxes(
                        tickformat="d", dtick=1 if len(db.students) < 12 else None
                    ),
                    config={"staticPlot": True},
                )
        with right:
            st.subheader("Latest registrations")
            table(d["history"][::-1][:6], ["Student", "Course"])
    st.subheader("Service queue")
    table(d["tickets"], ["Student", "Request", "Priority"])
elif page in (1, 2):
    student = page == 1
    noun = "student" if student else "course"
    k = noun + "s"
    keys = ids if student else codes
    with st.expander("Add a " + noun, icon=":material/add_circle:", key="create_" + k):
        with st.form(f"add-{k}-{revision}"):
            left, right = st.columns([1, 2])
            code = left.text_input(
                noun.title() + " ID",
                placeholder="S07" if student else "SE204",
                max_chars=100,
            ).strip()
            name = right.text_input(
                "Full name" if student else "Course name", max_chars=100
            ).strip()
            if st.form_submit_button(
                "Add " + noun, type="primary", icon=":material/add:"
            ):
                if not code or not name:
                    st.error("Enter both an ID and a name.")
                elif code in keys:
                    st.error(
                        f"{noun.title()} ID {code} already exists. Choose another ID or edit the existing record."
                    )
                else:
                    d[k].append([code, name])
                    if student:
                        d["marks"].append([None] * len(codes))
                    else:
                        for row in d["marks"]:
                            row.append(None)
                    save(f"{noun.title()} added successfully · {name} ({code})", code)
    st.subheader(f"All {k} · {len(keys)}")
    rows = d[k]
    if highlight in keys:
        rows = [[r[0], r[1], "New" if r[0] == highlight else ""] for r in rows[::-1]]
    table(rows, ["ID", "Name", "Status"], highlight=highlight, label=k)
    if keys:
        with st.expander("View, edit or delete a " + noun, expanded="confirm" in state):
            index = Hash(probe=student)
            for pos, item in enumerate(keys):
                index[item] = pos
            key = st.selectbox(
                "Choose a " + noun,
                keys,
                format_func=lambda x: f"{x} · {d[k][index[x]][1]}",
                on_change=cancel_confirmation,
            )
            i = index[key]
            if st.button("View record"):
                db.recent.access(key)
                st.write((db.students if student else db.courses)[i].label())
            if list(db.recent):
                st.caption("Recent · " + " → ".join(list(db.recent)[:6]))
            new = st.text_input(
                "Name", d[k][i][1], key=f"rename:{k}:{revision}:{key}", max_chars=100
            )
            if st.button("Save changes", type="primary"):
                if new.strip():
                    d[k][i][1] = new.strip()
                    save(f"{noun.title()} {key} updated successfully.")
                else:
                    st.error("Name cannot be empty.")
            if student and any(v["student"] == key for v in d["vouchers"]):
                st.info("This student has a fee history and cannot be deleted.")
            elif confirm(
                (k, key),
                "Delete " + noun,
                f"Delete {key}, its marks and related registrations"
                + (" and requests?" if student else "?"),
            ):
                d[k].pop(i)
                d["history"] = [r for r in db.history if r[0 if student else 1] != key]
                if student:
                    d["marks"].pop(i)
                    d["tickets"] = [r for r in db.tickets if r[0] != key]
                else:
                    for row in d["marks"]:
                        row.pop(i)
                save(f"{noun.title()} {key} deleted. Use Undo to restore it.")
elif page == 3:
    if not ids or not codes:
        st.info("Add a student and a course before registering.")

    def find_record(kind, options, label):
        query = (
            st.text_input(
                f"Search {kind}s",
                type="search",
                live=True,
                autocomplete="off",
                placeholder="Name or ID"
                if kind == "student"
                else "Title or course code",
                key=f"registration_{kind}",
                on_change=cancel_confirmation,
            )
            .strip()
            .casefold()
        )
        matches = [code for code in options if query in label(code).casefold()]
        if not matches:
            st.info(f"No matching {kind}. Clear the search or try another term.")
            return None
        if len(matches) == 1:
            st.text(label(matches[0]))
            return matches[0]
        return st.selectbox(
            kind.title(),
            matches,
            index=None,
            placeholder=f"Choose a {kind}",
            format_func=label,
            on_change=cancel_confirmation,
        )

    row = [
        find_record("student", ids, student_label),
        find_record("course", codes, course_label),
    ]
    if row in d["history"]:
        st.info("Already registered for this course.")
        if confirm(tuple(row), "Withdraw", f"Withdraw {row[0]} from {row[1]}?"):
            d["history"].remove(row)
            save("Registration withdrawn.")
    elif st.button("Register", disabled=None in row, type="primary"):
        d["history"].append(row)
        save(f"{row[0]} registered for {row[1]}.")
    st.subheader("Registration history")
    table(
        [(student_label(s), course_label(c)) for s, c in db.history],
        ["Student", "Course"],
    )
elif page == 4:
    ticket = [
        st.selectbox("Student", ids, format_func=student_label),
        st.text_input("Request", key=f"request{revision}", max_chars=100).strip(),
        st.slider("Priority · 1 is most urgent", 1, 5),
    ]
    if st.button("Join queue", disabled=not ids, type="primary"):
        if ticket[1]:
            d["tickets"].append(ticket)
            save("Request added to the queue.")
        else:
            st.error("Describe the request first.")
    table(list(db.tickets), ["Student", "Issue", "Priority"])
    with st.container(horizontal=True):
        if st.button("Serve next · FIFO", disabled=not db.tickets):
            queue = Ring(db.tickets)
            queue.dequeue()
            d["tickets"] = list(queue)
            save("Request assigned to " + state.staff.rotate() + ".")
        if st.button("Serve most urgent", disabled=not db.tickets):
            queue = Heap((row[2], i) for i, row in enumerate(db.tickets))
            d["tickets"].pop(queue.pop()[1])
            save("Urgent request assigned to " + state.staff.rotate() + ".")
elif page == 5:
    compare()
    search_trials()
    growth_chart()

elif page == 6:
    st.subheader("Academic merit scholarship")
    st.caption(
        "This fictional award goes to students with the highest average marks. "
        "Only recorded marks count. Students need at least one mark. "
        "If averages tie, the earlier student record wins."
    )
    count = st.number_input("Available awards", 1, 500, 2)
    h = Heap(maximum=True)
    for i, row in enumerate(db.marks):
        scores = [x for x in row if x is not None]
        if scores:
            h.add((sum(scores) / len(scores), -i))
    if not h:
        st.info("Save a mark in Results & merit to see eligible students.")
    else:
        st.subheader(f"Selected students · {min(count, len(h))} of {len(h)} eligible")
    for rank in range(min(count, len(h))):
        score, i = h.pop()
        st.write(f"**{rank + 1}.** {db.students[-i].label()} · {score:.2f}%")
elif page == 7:
    trees.show(ids, codes)
elif page == 8:
    results.merit(db, d, ids, codes, save, student_label, course_label)
elif page == 9:
    results.documents()
elif page == 10:
    planning.routes()
elif page == 11:
    planning.prerequisites(codes)
elif page == 12:
    planning.memory(db)
elif page == 13:
    explorer.show()
elif page == 14:
    coverage = Path("COVERAGE.md").read_text()
    chapter_summary(coverage)
    with st.expander("Full chapter matrix"):
        st.markdown(coverage)
    with st.expander("Theory and complexity notes"):
        st.markdown(Path("documentation/THEORY.md").read_text())

elif page == 15:
    from modules.finance import show

    show(d, save, student_label)
