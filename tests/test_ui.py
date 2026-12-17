from streamlit.testing.v1 import AppTest


def test_pages():
    app = AppTest.from_file("../app.py", default_timeout=20).run()
    assert not app.exception
    for page in app.sidebar.radio[0].options:
        app.sidebar.radio[0].set_value(page).run()
        assert not app.exception, page


def test_round_trip():
    app = AppTest.from_file("../app.py", default_timeout=20).run()
    app.sidebar.radio[0].set_value("Student Management").run()
    app.main.text_input[0].set_value("S11")
    app.main.text_input[1].set_value("Test Student")
    app.main.button[0].click().run()
    assert len(app.session_state["campus"].students) == 7
    app.sidebar.button[0].click().run()
    assert len(app.session_state["campus"].students) == 6
    app.sidebar.button[1].click().run()
    assert len(app.session_state["campus"].students) == 7
