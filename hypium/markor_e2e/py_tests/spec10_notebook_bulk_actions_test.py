"""Portable notebook selection edge-case tests."""
import labels as L
from helpers import list_titles_contain, assert_outcome
from pages import NotebookPage

TEST_TARGETS = [
    ("spec10_notebook_bulk_actions_test", "", "test_delete_cancel_keeps_selected_file"),
    ("spec10_notebook_bulk_actions_test", "", "test_fab_long_press_cycles_virtual_folder"),
]


def test_delete_cancel_keeps_selected_file(driver) -> None:
    notebook = NotebookPage(driver).open_via_default_path()
    before = notebook.row_titles()
    assert "notes.csv" in before, "public delete-cancel fixture must select notes.csv"
    selection = notebook.long_press_row("notes.csv")
    selection.open_delete_confirmation()
    assert driver.exists(key=L.NOTEBOOK_DELETE_CONFIRM_KEY), "Delete must open the public confirmation dialog"
    selection.cancel_delete()
    assert not driver.exists(key=L.NOTEBOOK_DELETE_CONFIRM_KEY), "Cancel must dismiss delete confirmation"
    assert notebook.row_titles() == before
    driver.force_stop_and_relaunch()
    assert_outcome(driver, list_titles_contain("notes.csv"))


def _return_from_virtual_folder(driver, notebook_rows, max_long_presses=5) -> None:
    acknowledged_virtual_state = False
    for _ in range(max_long_presses):
        driver.long_click_by_key(L.FAB_NEW_KEY)
        title = driver.current_title()
        rows = driver.list_row_titles()
        if title == "Notebook":
            assert acknowledged_virtual_state, "Long press cycle must acknowledge a virtual folder"
            assert rows == notebook_rows, "Returning to Notebook must restore exact row order"
            return
        if title:
            acknowledged_virtual_state = True
    raise AssertionError(
        f"Long press cycle did not return to Notebook within {max_long_presses} presses"
    )


def test_fab_long_press_cycles_virtual_folder(driver) -> None:
    notebook = NotebookPage(driver).open_via_default_path()
    before = notebook.row_titles()
    assert driver.current_title() == "Notebook"
    _return_from_virtual_folder(driver, before)

    # Relaunch only: fixture reseeding would hide persistence defects here.
    driver.force_stop_and_relaunch()
    assert driver.current_title() == "Notebook"
    assert driver.list_row_titles() == before


if __name__ == "__main__":
    import json
    import os
    from pathlib import Path
    import run_specs

    suite_result = run_specs.run_suite(Path(__file__).stem)
    payload = run_specs.build_payload([suite_result])
    os.write(1, (json.dumps(payload, indent=2, default=str) + "\n").encode("utf-8"))
    raise SystemExit(0 if payload.get("run_status") == "PASS" else 1)
