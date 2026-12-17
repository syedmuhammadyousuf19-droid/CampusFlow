from streamlit.testing.v1 import AppTest


def test_pages():
    app = AppTest.from_file('../app.py',default_timeout=20).run()
    assert not app.exception
    for page in app.sidebar.radio[0].options:
        app.sidebar.radio[0].set_value(page).run()
        assert not app.exception,page
