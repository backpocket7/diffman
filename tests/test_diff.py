from diffman.diff import build_diff


def kinds(result):
    return [row.kind for row in result.rows]


def test_equal_lines_are_aligned():
    result = build_diff("one\ntwo", "one\ntwo")

    assert kinds(result) == ["equal", "equal"]
    assert result.rows[1].left_no == 2
    assert result.rows[1].right_no == 2
    assert result.stats == {"equal": 2, "deleted": 0, "inserted": 0, "substituted": 0}


def test_delete_and_insert_rows_are_colored_by_kind():
    result = build_diff("one\ntwo", "one\nthree")

    assert kinds(result) == ["equal", "replace"]
    assert result.stats["substituted"] == 1
    assert "inline-del" in result.rows[1].left_html
    assert "inline-ins" in result.rows[1].right_html


def test_multiline_replacement_pairs_then_marks_excess():
    result = build_diff("a\nb\nc", "a\nx\ny\nz")

    assert kinds(result) == ["equal", "replace", "replace", "insert"]
    assert result.stats == {"equal": 1, "deleted": 0, "inserted": 1, "substituted": 2}


def test_html_is_escaped_before_inline_markup():
    result = build_diff("<old>", "<new>")

    assert "&lt;" in result.rows[0].left_html
    assert "&gt;" in result.rows[0].right_html
    assert "<old>" not in result.rows[0].left_html
    assert "<new>" not in result.rows[0].right_html


def test_blank_text_produces_no_rows():
    result = build_diff("", "")

    assert result.rows == []
    assert result.stats == {"equal": 0, "deleted": 0, "inserted": 0, "substituted": 0}

