"""Printable fictional documents. No payment instructions or bank identifiers."""

from io import BytesIO
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.pagesizes import A4
from modules.fees import ITEMS, balance, total


def render(title, copies, details, rows, summary):
    data = BytesIO()
    pdf = Canvas(data, pagesize=A4)
    pdf.setTitle("CampusFlow | " + title)

    def line(x, y, value, size=12, bold=False, width=490, color="#112D43"):
        font = "Helvetica-Bold" if bold else "Helvetica"
        text = " ".join(str(value).split())
        while text and pdf.stringWidth(text, font, size) > width:
            text = text[:-4] + "..." if len(text) > 4 else ""
        pdf.setFillColor(color)
        pdf.setFont(font, size)
        pdf.drawString(x, y, text)

    for copy in copies:
        for start in range(0, max(1, len(rows)), 13):
            pdf.setFillColor("#102D43")
            pdf.rect(0, 704, 596, 140, fill=1, stroke=0)
            line(42, 794, "CAMPUSFLOW    /    " + copy, 12, True, color="#7FE3D4")
            line(42, 742, title, 26, True, color="#FFFFFF")
            for i, text in enumerate(details):
                line(42, 662 - 25 * i, text, 12, width=512)
            for i, (name, value) in enumerate(rows[start : start + 13]):
                y = 545 - i * 32
                pdf.setFillColor("#E8F4F4" if i % 2 == 0 else "#F5F8FC")
                pdf.rect(42, y - 8, 510, 32, fill=1, stroke=0)
                line(52, y, name, width=335)
                line(398, y, value, 12, True, 148)
            line(42, 108, summary, 15, True, 510, "#087775")
            line(
                42,
                51,
                "FICTIONAL DEMO   /   NOT VALID FOR PAYMENT OR OFFICIAL USE",
                10,
                True,
            )
            pdf.showPage()
    pdf.save()
    return data.getvalue()


def voucher(v, student):
    rows = [(k, f"Rs. {x:,}") for k, x in zip(ITEMS, v["amounts"])]
    amount = total(v["amounts"], v["percent"])
    rows.extend(
        [
            (
                f"Tuition scholarship ({v['percent']}%)",
                f"- Rs. {sum(v['amounts']) - amount:,}",
            ),
            ("Total fees", f"Rs. {amount:,}"),
            ("Recorded payments", f"Rs. {amount - balance(v):,}"),
        ]
    )
    return render(
        "Semester fee voucher",
        ["STUDENT COPY", "UNIVERSITY COPY", "BANK COPY"],
        [student, v["number"], f"Semester {v['term']}    /    Due {v['due']}"],
        rows,
        f"Balance due     Rs. {balance(v):,}",
    )


def result(student, courses, marks):
    scores = [x for x in marks if x is not None]
    summary = (
        f"Average     {sum(scores) / len(scores):.2f}%"
        if scores
        else "No recorded marks"
    )
    return render(
        "Academic result card",
        ["STUDENT COPY"],
        [student, "Recorded marks out of 100"],
        [(c, "Pending" if m is None else str(m)) for c, m in zip(courses, marks)],
        summary,
    )
