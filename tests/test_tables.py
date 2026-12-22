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
