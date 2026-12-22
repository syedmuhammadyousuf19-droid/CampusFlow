from components.tables import table_html


def test_table_escapes_text_and_labels():
    html = table_html([{"ID": "<script>", "Name": "A & B", "<b>": None}])
    assert "<script>" not in html and "<b>" not in html
    assert "&lt;script&gt;" in html and "&lt;b&gt;" in html
    assert "A &amp; B" in html and "—" in html


def test_badge_only_for_new_record():
    records = [{"ID": "S10", "Status": "New"}, {"ID": "S11", "Status": ""}]
    html = table_html(records, highlight="S10")
    assert html.count('class="cf-new"') == 1
    assert html.count('scope="col"') == 2
    assert "cf-new" not in table_html(records)


def test_inline_directory_controls():
    html = table_html([{"ID": "S06", "Name": "Ali Mir"}], label="students")
    assert html.count("<table>") == 1
    assert 'aria-label="Search students"' in html
    assert "Search by ID or name" in html
    assert 'role="status"' in html and ">Clear</button>" in html
    assert html.count('aria-sort="none"') == 2
