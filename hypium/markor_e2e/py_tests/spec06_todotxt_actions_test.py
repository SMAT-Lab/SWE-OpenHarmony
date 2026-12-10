"""Portable Todo.txt mutation and persistence tests."""
import re

try:
    from . import labels as L
    from .pages import NotebookPage
except ImportError:
    import labels as L
    from pages import NotebookPage

TEST_TARGETS = [
    ("spec06_todotxt_actions_test", "", "test_toggle_done_priority_roundtrip"),
    ("spec06_todotxt_actions_test", "", "test_priority_dialog_writes_clears"),
    ("spec06_todotxt_actions_test", "", "test_context_dialog_extras_only"),
    ("spec06_todotxt_actions_test", "", "test_project_dialog_union"),
    ("spec06_todotxt_actions_test", "", "test_due_date_picker_writes_clears"),
    ("spec06_todotxt_actions_test", "", "test_sort_reorders_and_persists"),
    ("spec06_todotxt_actions_test", "", "test_archive_moves_done_to_done_txt"),
]


def _todo(driver, body: str | None = None):
    editor = NotebookPage(driver).open_via_default_path().tap_row("todo.todo.txt")
    if body is not None:
        editor.set_text(body)
        assert editor.text() == body, "set_text did not update the live public editor field"
        editor.save()
        driver.force_stop_and_relaunch()
        editor = NotebookPage(driver).tap_row("todo.todo.txt")
        assert editor.text() == body, "saved editor text did not reach the public backing file/model"
    editor.cursor_line(0)
    return editor


def test_toggle_done_priority_roundtrip(driver) -> None:
    original = "(A) Buy milk +shopping @home\n"
    editor = _todo(driver, original)
    editor.run_action("action_toggle_done")
    completed = editor.text()
    assert re.match(r"^x \d{4}-\d{2}-\d{2} ", completed), completed
    assert "Buy milk +shopping @home" in completed, completed
    editor.run_action("action_toggle_done")
    assert editor.text() == original


def test_priority_dialog_writes_clears(driver) -> None:
    editor = _todo(driver, "Buy milk +shopping @home\n")
    editor.run_action("action_priority")
    driver.click_by_key(L.TODO_PRIORITY_B_KEY)
    driver.click_by_key(L.TODO_DIALOG_OK_KEY)
    assert editor.text().startswith("(B) "), editor.text()
    editor.run_action("action_priority")
    driver.click_by_key(L.TODO_CLEAR_PRIORITY_KEY)
    driver.click_by_key(L.TODO_DIALOG_OK_KEY)
    assert not editor.text().startswith("("), editor.text()


def test_context_dialog_extras_only(driver) -> None:
    editor = _todo(driver, "Call shop\n")
    editor.run_action("abid_todotxt_add_context")
    visible = set(driver.visible_texts())
    assert {"home", "shop"}.issubset(visible), visible
    assert "shopping" not in visible, "Project tokens must not leak into context choices"
    driver.click_by_key(L.TODO_CONTEXT_HOME_KEY)
    driver.click_by_key(L.TODO_DIALOG_OK_KEY)
    assert "@home" in editor.text()


def test_project_dialog_union(driver) -> None:
    editor = _todo(driver, "Plan event\n")
    editor.run_action("abid_todotxt_add_project")
    visible = set(driver.visible_texts())
    expected = {"shopping", "family", "reading", "work", "travel", "music", "video"}
    assert expected.issubset(visible), expected - visible
    driver.click_by_key(L.TODO_PROJECT_VIDEO_KEY)
    driver.click_by_key(L.TODO_DIALOG_OK_KEY)
    assert "+video" in editor.text()


def test_due_date_picker_writes_clears(driver) -> None:
    editor = _todo(driver, "Plan event\n")
    editor.run_action("action_time")
    driver.set_text_by_id(L.TODO_DUE_INPUT_ID, "2026-12-31")
    driver.click_by_key(L.TODO_DIALOG_OK_KEY)
    assert "due:2026-12-31" in editor.text()
    editor.run_action("action_time")
    driver.click_by_key(L.TODO_CLEAR_DUE_KEY)
    driver.click_by_key(L.TODO_DIALOG_OK_KEY)
    assert "due:" not in editor.text()


def test_sort_reorders_and_persists(driver) -> None:
    editor = _todo(driver, "(C) third\n(A) first\n(B) second\n")
    editor.run_action("action_sort")
    driver.click_by_key(L.TODO_SORT_PRIORITY_KEY)
    driver.click_by_key(L.TODO_DIALOG_OK_KEY)
    expected = "(A) first\n(B) second\n(C) third\n"
    assert editor.text() == expected
    editor.save()
    driver.force_stop_and_relaunch()
    editor = NotebookPage(driver).tap_row("todo.todo.txt")
    assert editor.text() == expected


def test_archive_moves_done_to_done_txt(driver) -> None:
    editor = _todo(driver, "x 2026-01-03 finished\nactive task\n")
    editor.save()
    editor.run_action("abid_todotxt_archive_done_tasks")
    driver.click_by_key(L.TODO_DIALOG_OK_KEY)
    assert "finished" not in editor.text()
    assert "active task" in editor.text()
    driver.force_stop_and_relaunch()
    notebook = NotebookPage(driver)
    assert "done.txt" in notebook.row_titles()
    done = notebook.tap_row("done.txt")
    assert "finished" in done.text()


if __name__ == "__main__":
    import json
    import os
    from pathlib import Path
    import run_specs

    suite_result = run_specs.run_suite(Path(__file__).stem)
    payload = run_specs.build_payload([suite_result])
    os.write(1, (json.dumps(payload, indent=2, default=str) + "\n").encode("utf-8"))
    raise SystemExit(0 if payload.get("run_status") == "PASS" else 1)
