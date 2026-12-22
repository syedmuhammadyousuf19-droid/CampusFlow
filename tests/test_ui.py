from streamlit.testing.v1 import AppTest
import pytest


def show(page):
    app = AppTest.from_file("../app.py", default_timeout=20).run()
    app.button(key=f"nav{page}").click().run()
    assert not app.exception
    return app


def click(app, label):
    next(b for b in app.main.button if b.label == label).click().run()
    assert not app.exception


def test_pages():
    app = show(0)
    for i in range(16):
        app.button(key=f"nav{i}").click().run()
        assert not app.exception, i
        assert app.session_state.current == i


@pytest.mark.parametrize(
    "page,noun,code", [(1, "student", "S11"), (2, "course", "CS88")]
)
def test_round_trip(page, noun, code):
    app = show(page)

    def add():
        app.main.text_input[0].set_value(code)
        app.main.text_input[1].set_value("New name")
        click(app, "Add " + noun)

    add()
    assert code in app.success[0].value
    assert app.main.text_input[0].value == ""
    add()
    assert "already exists" in app.error[0].value
    assert app.main.text_input[0].value == code
    app.main.selectbox[-1].set_value(code).run()
    click(app, "Delete " + noun)
    assert app.warning
    click(app, "Confirm delete " + noun)
    assert "deleted" in app.success[0].value
    next(b for b in app.sidebar.button if b.label == "Undo").click().run()
    assert "undone" in app.success[0].value
    next(b for b in app.sidebar.button if b.label == "Redo").click().run()
    assert "reapplied" in app.success[0].value


def test_map():
    app = show(10)
    assert "7 min walk" in app.success[0].value
    app.selectbox(key="destination").set_value("Gate").run()
    assert "0 min" in app.success[0].value
    click(app, "Reset map")
    assert "7 min" in app.success[0].value


def test_guided_visualizer():
    app = show(13)
    click(app, "Append")
    assert not app.error
    assert "8" in app.main.code[1].value
    click(app, "Next step")
    assert app.main.slider[0].value == 2
    click(app, "Previous step")
    assert app.main.slider[0].value == 1
    click(app, "Reset demonstration")
    assert app.main.slider[0].value == 1


def test_status_messages():
    app = show(4)
    app.main.text_input[0].set_value("Transcript")
    click(app, "Join queue")
    assert app.success and app.main.text_input[0].value == ""
    click(app, "Serve most urgent")
    assert "assigned" in app.success[0].value
    app.button(key="nav8").click().run()
    click(app, "Save mark")
    assert "saved" in app.success[0].value


def test_jump_and_quick_links():
    app = show(0)
    app.button(key="open10").click().run()
    assert app.selectbox(key="jump").value == 10
    app.selectbox(key="jump").set_value(14).run()
    assert app.main.title[0].value == "Textbook guide"
    for n in range(1, 16):
        app.main.selectbox[-1].set_value(n).run()
        assert app.main.subheader and not app.exception


def test_tree_feedback():
    app = show(7)
    click(app, "Insert")
    assert "Inserted" in app.info[0].value
    click(app, "Insert")
    assert "already exists" in app.info[0].value
    click(app, "Delete")
    assert "Deleted" in app.info[0].value
    click(app, "Find")
    assert "not found" in app.info[0].value


def test_documents_empty_search():
    app = show(9)
    app.main.text_input[0].set_value("unmatched search").run()
    assert "No matches" in app.info[0].value


def test_performance_results():
    app = show(5)
    grids = [
        el.proto.body for el in app.get("html") if 'class="cf-table"' in el.proto.body
    ]
    assert [grid.count("<tr>") - 1 for grid in grids] == [9, 3]
    assert any(
        "measurements" in el.proto.body and "Bubble" in el.proto.body
        for el in app.get("html")
    )
    app.main.text_input[0].set_value("bad input").run()
    assert app.error
    app.button(key="nav0").click().run()
    assert app.main.title[0].value == "Dashboard"


def test_dashboard_counter_targets_follow_records():
    import re

    app = show(1)
    app.main.text_input[0].set_value("S11")
    app.main.text_input[1].set_value("Test Student")
    click(app, "Add student")
    app.button(key="nav0").click().run()
    markup = next(
        el.proto.body for el in app.get("html") if 'class="stats"' in el.proto.body
    )
    counts = re.findall(r'data-total="(\d+)">(\d+)</b>', markup)
    snapshot = app.session_state.campus.snapshot()
    expected = [
        str(len(snapshot[k])) for k in ("students", "courses", "history", "tickets")
    ]
    assert counts == [(x, x) for x in expected]


def test_graph_operations_stay_with_graph_mode():
    app = show(13)
    app.main.selectbox[1].set_value("Graph").run()
    app.checkbox[0].set_value(True).run()
    app.main.selectbox[-1].set_value("topo").run()
    click(app, "Topo")
    assert not app.error
    app.checkbox[0].set_value(False).run()
    assert not app.error
    app.main.selectbox[-1].set_value("forest").run()
    click(app, "Forest")
    assert not app.error


def test_registration_search():
    app = show(3)
    student = "registration_student"
    course = "registration_course"
    app.text_input(key=student).set_value("06").run()
    app.text_input(key=course).set_value("data str").run()
    assert any("Already registered" in m.value for m in app.info)
    app.text_input(key=course).set_value("missing").run()
    assert next(b for b in app.main.button if b.label == "Register").disabled
    app.text_input(key=student).set_value("zara").run()
    app.text_input(key=course).set_value("ma101").run()
    click(app, "Register")
    assert ["S01", "MA101"] in app.session_state.campus.snapshot()["history"]


def test_scholarship_selection():
    app = show(6)
    app.main.number_input[0].set_value(4).run()
    assert any("4 of 6 eligible" in h.value for h in app.subheader)
    assert any("92.75%" in m.value for m in app.markdown)


def test_fee_workflow():
    app = show(15)
    app.number_input(key="discount_S04_3").set_value(25).run()
    click(app, "Generate voucher")
    assert len(app.session_state.campus.vouchers) == 1
    assert not any(b.label == "Generate voucher" for b in app.main.button)
    app.main.radio[0].set_value("Ledger").run()
    click(app, "Queue payment")
    click(app, "Process oldest payment")
    assert app.session_state.campus.vouchers[0]["payments"][0][1] == 53750
    app.main.radio[0].set_value("Student profile").run()
    assert not app.exception
    app.button(key="nav0").click().run()
    assert not app.exception


def test_reset_demo_undo():
    app = show(1)
    app.main.text_input[0].set_value("S88")
    app.main.text_input[1].set_value("Test Student")
    click(app, "Add student")
    next(
        b for b in app.sidebar.button if b.label == "Restore sample records"
    ).click().run()
    assert len(app.session_state.campus.students) == 6
    next(b for b in app.sidebar.button if b.label == "Undo").click().run()
    assert len(app.session_state.campus.students) == 7


def test_browser_restore_validation():
    from components.autosave import restore_browser

    db, version = restore_browser(None)
    assert version is None
    d = db.snapshot()
    d["students"][0][1] = "Example"
    restored, version = restore_browser({"version": "v1", "records": d})
    assert restored.snapshot() == d and version == "v1"
    with pytest.raises(ValueError):
        restore_browser({"version": "v2", "records": d | {"marks": []}})
