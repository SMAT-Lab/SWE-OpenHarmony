"""Portable Markdown toolbar transformation tests."""
from pages import NotebookPage

TEST_TARGETS = [
    ("spec05_editor_format_toolbar_test", "", "test_bold_surround_inserts_markers"),
    ("spec05_editor_format_toolbar_test", "", "test_bold_surround_and_reverse"),
    ("spec05_editor_format_toolbar_test", "", "test_checkbox_toggle_bidirectional"),
    ("spec05_editor_format_toolbar_test", "", "test_heading_set_and_unset"),
    ("spec05_editor_format_toolbar_test", "", "test_ordered_list_mutates_active_line_only"),
    ("spec05_editor_format_toolbar_test", "", "test_indent_deindent_renumber"),
    ("spec05_editor_format_toolbar_test", "", "test_delete_lines"),
    ("spec05_editor_format_toolbar_test", "", "test_duplicate_lines"),
    ("spec05_editor_format_toolbar_test", "", "test_move_line_up"),
]


def _editor(driver, body: str, line: int = 0):
    editor = NotebookPage(driver).open_via_default_path().tap_row("sample.md")
    editor.set_text(body)
    editor.cursor_line(line)
    return editor


def test_bold_surround_inserts_markers(driver) -> None:
    editor = _editor(driver, "alpha\nbeta\n")
    editor.run_action("action_bold")
    assert editor.text() == "**alpha**\nbeta\n"


def test_bold_surround_and_reverse(driver) -> None:
    editor = _editor(driver, "alpha\nbeta\n")
    editor.run_action("action_bold")
    assert editor.text() == "**alpha**\nbeta\n"
    editor.run_action("action_bold")
    assert editor.text() == "alpha\nbeta\n"


def test_checkbox_toggle_bidirectional(driver) -> None:
    editor = _editor(driver, "- [ ] task\nother\n")
    editor.run_action("action_checkbox")
    assert editor.text() == "- [x] task\nother\n"
    editor.run_action("action_checkbox")
    assert editor.text() == "- [ ] task\nother\n"


def test_heading_set_and_unset(driver) -> None:
    editor = _editor(driver, "heading\nbody\n")
    editor.run_action("action_h1")
    assert editor.text() == "# heading\nbody\n"
    editor.run_action("action_h1")
    assert editor.text() == "heading\nbody\n"


def test_ordered_list_mutates_active_line_only(driver) -> None:
    editor = _editor(driver, "apple\nbanana\n")
    editor.run_action("action_ordered_list")
    assert editor.text() == "1. apple\nbanana\n"


def test_indent_deindent_renumber(driver) -> None:
    original = "1. first\n2. second\n3. third\n"
    editor = _editor(driver, original, line=1)
    editor.run_action("action_indent")
    indented = editor.text().splitlines()
    assert len(indented) == 3, indented
    assert indented[0] == "1. first", indented
    assert indented[1].startswith((" ", "\t")), indented
    assert indented[1].lstrip().endswith(". second"), indented
    assert indented[2] == "2. third", indented
    editor.run_action("action_deindent")
    assert editor.text() == original


def test_delete_lines(driver) -> None:
    editor = _editor(driver, "keep\ndelete me\nafter\n", line=1)
    editor.run_action("action_delete_lines")
    assert editor.text() == "keep\nafter\n"


def test_duplicate_lines(driver) -> None:
    editor = _editor(driver, "first\ncopy me\nlast\n", line=1)
    editor.run_action("action_duplicate")
    assert editor.text() == "first\ncopy me\ncopy me\nlast\n"


def test_move_line_up(driver) -> None:
    editor = _editor(driver, "first\nsecond\nthird\n", line=1)
    editor.run_action("action_move_up")
    assert editor.text() == "second\nfirst\nthird\n"


if __name__ == "__main__":
    import json
    import os
    from pathlib import Path
    import run_specs

    suite_result = run_specs.run_suite(Path(__file__).stem)
    payload = run_specs.build_payload([suite_result])
    os.write(1, (json.dumps(payload, indent=2, default=str) + "\n").encode("utf-8"))
    raise SystemExit(0 if payload.get("run_status") == "PASS" else 1)
