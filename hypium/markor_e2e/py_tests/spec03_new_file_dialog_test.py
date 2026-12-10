"""Portable New File and New Folder workflow tests."""
import re

from helpers import list_titles_contain, list_titles_exclude, assert_outcome
from pages import NotebookPage

TEST_TARGETS = [
    ("spec03_new_file_dialog_test", "", "test_format_spinner_syncs_extension"),
    ("spec03_new_file_dialog_test", "", "test_ok_creates_file_force_save_empty"),
    ("spec03_new_file_dialog_test", "", "test_ok_no_overwrite_existing_nonempty"),
    ("spec03_new_file_dialog_test", "", "test_folder_button_creates_directory"),
    ("spec03_new_file_dialog_test", "", "test_cancel_dismisses_no_write"),
    ("spec03_new_file_dialog_test", "", "test_no_name_defaults_to_timestamp"),
]


def test_format_spinner_syncs_extension(driver) -> None:
    notebook = NotebookPage(driver).open_via_default_path()
    dialog = notebook.open_new_file_dialog()
    dialog.select_format("To-Do")
    assert dialog.extension() == ".todo.txt"
    dialog.set_name("format-synced")
    dialog.confirm_file()
    assert_outcome(driver, list_titles_contain("format-synced.todo.txt"))
    editor = notebook.tap_row("format-synced.todo.txt")
    assert driver.exists(key="abid_todotxt_add_context"), (
        "created To-Do file must open with the To-Do action template"
    )
    driver.force_stop_and_relaunch()
    assert_outcome(driver, list_titles_contain("format-synced.todo.txt"))


def test_ok_creates_file_force_save_empty(driver) -> None:
    notebook = NotebookPage(driver).open_via_default_path()
    before = set(notebook.row_titles())
    dialog = notebook.open_new_file_dialog()
    dialog.set_name("portable-created")
    dialog.confirm_file()
    after = set(notebook.row_titles())
    assert after - before == {"portable-created.md"}, (before, after)
    assert before.issubset(after), "Creating a file must preserve every public fixture row"
    editor = notebook.tap_row("portable-created.md")
    assert editor.text() == "", "The created file must start with empty content"
    driver.force_stop_and_relaunch()
    editor = NotebookPage(driver).tap_row("portable-created.md")
    assert editor.text() == "", "The empty file must survive a natural relaunch"


def test_ok_no_overwrite_existing_nonempty(driver) -> None:
    notebook = NotebookPage(driver).open_via_default_path()
    before = notebook.row_titles()
    dialog = notebook.open_new_file_dialog()
    dialog.set_name("notes")
    dialog.confirm_file()
    assert notebook.row_titles() == before, "A name conflict must not create another row"
    driver.force_stop_and_relaunch()
    notebook = NotebookPage(driver).open_via_default_path()
    assert notebook.row_titles() == before, "The notebook still shows the same titles after relaunch"
    editor = notebook.tap_row("notes.md")
    assert "# Notes" in editor.text(), "Existing non-empty file must not be overwritten"


def test_folder_button_creates_directory(driver) -> None:
    notebook = NotebookPage(driver).open_via_default_path()
    before = set(notebook.row_titles())
    dialog = notebook.open_new_file_dialog()
    dialog.set_name("portable-folder")
    dialog.confirm_folder()
    after = set(notebook.row_titles())
    assert after - before == {"portable-folder"}, (before, after)
    assert before.issubset(after), "Creating a folder must preserve every public fixture row"
    notebook.open_folder("portable-folder")
    assert notebook.row_titles() == [], "A newly created folder must open as an empty directory"
    driver.force_stop_and_relaunch()
    notebook = NotebookPage(driver).open_via_default_path()
    notebook.open_folder("portable-folder")
    assert notebook.row_titles() == [], "The created directory must survive a natural relaunch"


def test_cancel_dismisses_no_write(driver) -> None:
    notebook = NotebookPage(driver).open_via_default_path()
    dialog = notebook.open_new_file_dialog()
    dialog.set_name("cancelled-file")
    dialog.cancel()
    assert not driver.exists(key="new_file_dialog__cancel"), "Cancel must dismiss NewFileDialog"
    assert_outcome(driver, list_titles_exclude("cancelled-file.md"))
    driver.force_stop_and_relaunch()
    assert_outcome(driver, list_titles_exclude("cancelled-file.md"))


def test_no_name_defaults_to_timestamp(driver) -> None:
    notebook = NotebookPage(driver).open_via_default_path()
    before = set(notebook.row_titles())
    dialog = notebook.open_new_file_dialog()
    dialog.set_name("")
    dialog.confirm_file()
    created = set(notebook.row_titles()) - before
    assert len(created) == 1, created
    name = next(iter(created))
    assert re.fullmatch(r"\d{4}[-_]\d{2}[-_]\d{2}.*\.md", name), name
    driver.force_stop_and_relaunch()
    assert_outcome(driver, list_titles_contain(name))


if __name__ == "__main__":
    import json
    import os
    from pathlib import Path
    import run_specs

    suite_result = run_specs.run_suite(Path(__file__).stem)
    payload = run_specs.build_payload([suite_result])
    os.write(1, (json.dumps(payload, indent=2, default=str) + "\n").encode("utf-8"))
    raise SystemExit(0 if payload.get("run_status") == "PASS" else 1)
