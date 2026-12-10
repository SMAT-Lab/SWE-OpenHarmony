"""Portable notebook file-lifecycle tests over the public seed."""
import labels as L
from helpers import list_titles_contain, list_titles_exclude, assert_outcome
from pages import NotebookPage

TEST_TARGETS = [
    ("spec02_notebook_browser_test", "", "test_delete_confirm_removes_files"),
    ("spec02_notebook_browser_test", "", "test_rename_updates_store_list_and_content"),
    ("spec02_notebook_browser_test", "", "test_favourite_persists_across_reload"),
    ("spec02_notebook_browser_test", "", "test_sort_dialog_reorders_list"),
    ("spec02_notebook_browser_test", "", "test_search_returns_matches"),
    ("spec02_notebook_browser_test", "", "test_checkall_clearselection_toggle"),
    ("spec02_notebook_browser_test", "", "test_move_relocates_file"),
]


def test_delete_confirm_removes_files(driver) -> None:
    notebook = NotebookPage(driver).open_via_default_path()
    before = notebook.row_titles()
    notebook.long_press_row("notes.csv").delete(confirm=True)
    assert_outcome(
        driver,
        list_titles_exclude("notes.csv"),
        list_titles_contain("notes.md"),
    )
    assert set(notebook.row_titles()) == set(before) - {"notes.csv"}
    driver.force_stop_and_relaunch()
    assert_outcome(
        driver,
        list_titles_exclude("notes.csv"),
        list_titles_contain("notes.md"),
    )
    assert set(NotebookPage(driver).row_titles()) == set(before) - {"notes.csv"}


def test_rename_updates_store_list_and_content(driver) -> None:
    notebook = NotebookPage(driver).open_via_default_path()
    notebook.long_press_row("notes.md").rename("renamed-notes.md")
    assert_outcome(
        driver,
        list_titles_exclude("notes.md"),
        list_titles_contain("renamed-notes.md"),
    )
    editor = notebook.tap_row("renamed-notes.md")
    assert "# Notes" in editor.text(), "Rename must preserve public fixture content"
    driver.press_back()
    driver.force_stop_and_relaunch()
    assert_outcome(driver, list_titles_contain("renamed-notes.md"))


def test_favourite_persists_across_reload(driver) -> None:
    notebook = NotebookPage(driver).open_via_default_path()
    selection = notebook.long_press_row("sample.md")
    selection.add_to_favourites()
    if driver.exists(key=L.NOTEBOOK_CLEAR_SELECTION_KEY):
        selection.clear()
    notebook.open_virtual_folder("Favourites")
    assert driver.current_title() == "Favourites", "Favourites must become the active virtual folder"
    assert_outcome(
        driver,
        list_titles_contain("sample.md"),
        list_titles_exclude("notes.csv"),
    )
    driver.force_stop_and_relaunch()
    notebook = NotebookPage(driver)
    notebook.open_virtual_folder("Favourites")
    assert driver.current_title() == "Favourites", "Favourites must remain a distinct filtered view"
    assert_outcome(
        driver,
        list_titles_contain("sample.md"),
        list_titles_exclude("notes.csv"),
    )


def test_sort_dialog_reorders_list(driver) -> None:
    notebook = NotebookPage(driver).open_via_default_path()
    before = notebook.row_titles()
    notebook.open_sort()
    driver.click_by_key(L.NOTEBOOK_SORT_NAME_ASC_KEY)
    after = notebook.row_titles()
    ascending = sorted(before, key=str.casefold)
    assert after == ascending, (
        f"Name-order choice must sort visible public rows: before={before}, after={after}"
    )
    driver.force_stop_and_relaunch()
    reopened = NotebookPage(driver).row_titles()
    assert reopened == after, (
        f"folder-local sort order must persist after relaunch: after={after}, reopened={reopened}"
    )


def test_search_returns_matches(driver) -> None:
    notebook = NotebookPage(driver).open_via_default_path()
    notebook.search("notes")
    rows = notebook.row_titles()
    assert rows, "Search must return the matching public fixtures"
    assert all("notes" in name.casefold() for name in rows), rows
    assert {"notes.md", "notes.csv"}.issubset(set(rows)), rows


def test_checkall_clearselection_toggle(driver) -> None:
    notebook = NotebookPage(driver).open_via_default_path()
    visible_count = len(notebook.row_titles())
    selection = notebook.long_press_row("sample.md")
    selection.select_all()
    selected, total = selection.count()
    assert (selected, total) == (visible_count, visible_count)
    selection.clear()
    assert driver.exists(key=L.NOTEBOOK_GO_TO_KEY), (
        "Clear selection must leave selection mode and restore normal notebook actions"
    )


def test_move_relocates_file(driver) -> None:
    notebook = NotebookPage(driver).open_via_default_path()
    notebook.long_press_row("notes.md").move_to_sub()
    assert_outcome(driver, list_titles_exclude("notes.md"))
    notebook.open_folder("sub", expected_row="child.md")
    assert_outcome(driver, list_titles_contain("notes.md"))
    driver.force_stop_and_relaunch()
    notebook = NotebookPage(driver)
    notebook.open_folder("sub", expected_row="child.md")
    assert_outcome(driver, list_titles_contain("notes.md"))


if __name__ == "__main__":
    import json
    import os
    from pathlib import Path
    import run_specs

    suite_result = run_specs.run_suite(Path(__file__).stem)
    payload = run_specs.build_payload([suite_result])
    os.write(1, (json.dumps(payload, indent=2, default=str) + "\n").encode("utf-8"))
    raise SystemExit(0 if payload.get("run_status") == "PASS" else 1)
