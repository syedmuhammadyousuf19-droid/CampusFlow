from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
import streamlit as st
from components.tables import table
from modules.fees import DEFAULT, ITEMS, Ledger, balance, issue, status, total
from modules.printouts import result, voucher


def show(d, save, student_label):
    st.caption("Fictional semester fees in PKR. No real money is accepted.")
    today = datetime.now(ZoneInfo("Asia/Karachi")).date()
    day = today.isoformat()
    rows = d["vouchers"]
    ledger = Ledger(rows, d["queue"])
    names = dict(d["students"])
    if not names:
        st.info("Add a student to create a voucher.")
        return
    outstanding = sum(balance(v) for v in rows)
    collected = sum(amount for _, _, amount in ledger.history)
    left, right = st.columns(2)
    left.metric("Outstanding", f"Rs. {outstanding:,}")
    right.metric("Collected", f"Rs. {collected:,}")
    if ledger.due:
        due, n = ledger.due.pop()
        st.caption(f"Earliest outstanding voucher · {n} · due {due}")
    mode = st.radio(
        "Fee tools",
        ["Issue voucher", "Ledger", "Student profile"],
        horizontal=True,
        label_visibility="collapsed",
    )
    if mode != "Ledger":
        sid = st.selectbox("Student", list(names), format_func=student_label)
        own = [v for v in rows if v["student"] == sid]
        if mode == "Student profile":
            marks = d["marks"][list(names).index(sid)]
            labels = [f"{c} · {name}" for c, name in d["courses"]]
            registered = {c for s, c in d["history"] if s == sid}
            st.subheader("Academic record")
            table(
                [
                    (label, "Yes" if c in registered else "No", mark)
                    for label, (c, _), mark in zip(labels, d["courses"], marks)
                ],
                ["Course", "Registered", "Mark"],
            )
            st.download_button(
                "Download result card",
                result(student_label(sid), labels, marks),
                "result.pdf",
                "application/pdf",
                on_click="ignore",
            )
            st.subheader("Fee history")
            table(
                [(v["term"], v["number"], balance(v), status(v, day)) for v in own],
                ["Semester", "Voucher", "Due (Rs.)", "Status"],
            )
            table(
                [
                    (dt, n, x)
                    for dt, n, x in ledger.history
                    if ledger.index[n]["student"] == sid
                ],
                ["Date", "Voucher", "Payment (Rs.)"],
            )
            return
        term = st.number_input("Semester", 1, 12, 3)
        existing = next((v for v in own if v["term"] == term), None)
        if existing:
            st.subheader("Issued voucher")
            st.caption(
                f"{existing['number']} · Due {existing['due']} · {status(existing, day)}"
            )
            st.write(
                f"Tuition scholarship {existing['percent']}% · Balance Rs. {balance(existing):,}"
            )
            download(existing, student_label)
            table(list(zip(ITEMS, existing["amounts"])), ["Fee", "Amount (Rs.)"])
            return
        previous = next((v for v in rows[::-1] if v["term"] == term), None)
        defaults = previous["amounts"] if previous else DEFAULT
        with st.expander("Semester fee structure"):
            st.caption(
                "The last voucher in this semester supplies the starting fees. Changes apply only to this voucher."
            )
            amounts = [
                st.number_input(k, 0, 10000000, x, key=f"fee_{term}_{k}")
                for k, x in zip(ITEMS, defaults)
            ]
        percent = st.number_input(
            "Tuition scholarship (%)", 0, 100, 0, key=f"discount_{sid}_{term}"
        )
        st.caption(
            "Set the approved percentage manually. The merit ranking is advisory."
        )
        due = st.date_input("Due date", today + timedelta(days=14))
        payable = total(amounts, percent)
        st.metric("Total payable", f"Rs. {payable:,}")
        if st.button(
            "Generate voucher", type="primary", disabled=not sum(amounts) or not due
        ):
            v = issue(sid, term, amounts, percent, due.isoformat())
            rows.append(v)
            save("Voucher created · " + v["number"])
        return
    if not rows:
        st.info("Issue a voucher to start the ledger.")
        return
    overdue = sum(status(v, day) == "Overdue" for v in rows)
    st.progress(
        collected / (outstanding + collected or 1),
        text=f"{len(rows)} vouchers · {overdue} overdue",
    )
    order = st.selectbox(
        "Order by", ["Newest", "Highest balance", "Earliest due", "Semester"]
    )
    display = ledger.ordered(order)
    table(
        [
            (
                v["number"],
                student_label(v["student"]),
                v["term"],
                v["due"],
                balance(v),
                status(v, day),
            )
            for v in display
        ],
        ["Voucher", "Student", "Semester", "Due", "Balance", "Status"],
    )
    n = st.selectbox(
        "Choose voucher",
        [v["number"] for v in rows[::-1]],
        format_func=lambda n: f"{n} · {names[ledger.index[n]['student']]}",
    )
    v = ledger.index[n]
    download(v, student_label)
    if balance(v) and not v["pending"]:
        amount = st.number_input(
            "Simulated payment (Rs.)",
            1,
            balance(v),
            balance(v),
            key=f"amount_{n}_{balance(v)}",
        )
        if st.button("Queue payment"):
            v["pending"] = amount
            d["queue"].append(n)
            save("Payment queued. Process the oldest request to record it.")
    if ledger.requests:
        first = d["queue"][0]
        st.write(f"Next payment · {first} · Rs. {ledger.index[first]['pending']:,}")
        if st.button("Process oldest payment", type="primary"):
            number = ledger.process(day)
            d["queue"] = list(ledger.requests)
            save("Payment recorded · " + number)
    st.subheader("Payment history")
    table(list(ledger.history), ["Date", "Voucher", "Payment (Rs.)"])


def download(v, label):
    st.download_button(
        "Download voucher PDF",
        voucher(v, label(v["student"])),
        v["number"] + ".pdf",
        "application/pdf",
        on_click="ignore",
    )
