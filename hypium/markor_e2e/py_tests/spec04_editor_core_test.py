"""Portable editor persistence, format, wrap, and search tests."""
import labels as L
from helpers import assert_outcome, editor_text_matches
from pages import NotebookPage

TEST_TARGETS = [
    ("spec04_editor_core_test", "", "test_open_restores_format_state"),
    ("spec04_editor_core_test", "", "test_open_restores_per_path_state"),
    ("spec04_editor_core_test", "", "test_manual_save_writes_any_length"),
    ("spec04_editor_core_test", "", "test_wrap_toggle_rehosts_and_persists"),
    ("spec04_editor_core_test", "", "test_format_radio_group_swaps_action_set"),
    ("spec04_editor_core_test", "", "test_in_editor_search_panel_counts_matches"),
]


def _open(driver, name: str = "sample.md"):
    return NotebookPage(driver).open_via_default_path().tap_row(name)


def test_open_restores_format_state(driver) -> None:
    editor = _open(driver)
    editor.select_format("Plain Text")
    driver.force_stop_and_relaunch()
    editor = NotebookPage(driver).tap_row("sample.md")
    assert editor.format_selected("Plain Text"), "Per-file format must survive reopen"


def test_open_restores_per_path_state(driver) -> None:
    notes = _open(driver, "notes.md")
    notes_wrap = notes.word_wrap()
    notes.back_to_notebook()
    sample = NotebookPage(driver).tap_row("sample.md")
    sample_wrap = sample.word_wrap()
    sample.back_to_notebook()
    sample = _open(driver)
    sample.select_format("Plain Text")
    sample.toggle_word_wrap()
    sample.back_to_notebook()
    notes = NotebookPage(driver).tap_row("notes.md")
    assert notes.format_selected("Markdown"), "Format state must not leak to another path"
    notes.back_to_notebook()
    notes = NotebookPage(driver).tap_row("notes.md")
    assert notes.word_wrap() is notes_wrap, "Word-wrap state must stay scoped to notes.md"
    notes.back_to_notebook()
    sample = NotebookPage(driver).tap_row("sample.md")
    assert sample.format_selected("Plain Text"), "Original path must retain its format"
    sample.back_to_notebook()
    sample = NotebookPage(driver).tap_row("sample.md")
    assert sample.word_wrap() is (not sample_wrap), "Original path must retain its wrap state"


def test_manual_save_writes_any_length(driver) -> None:
    editor = _open(driver)
    editor.set_text("x")
    editor.save()
    editor.back_to_notebook()
    editor = NotebookPage(driver).tap_row("sample.md")
    assert_outcome(
        driver,
        editor_text_matches(lambda text: text == "x", "one-byte manual save", "persistence_reload"),
    )
    driver.force_stop_and_relaunch()
    editor = NotebookPage(driver).tap_row("sample.md")
    assert editor.text() == "x"


def test_wrap_toggle_rehosts_and_persists(driver) -> None:
    editor = _open(driver)
    before = editor.word_wrap()
    editor.back_to_notebook()
    editor = NotebookPage(driver).tap_row("sample.md")
    editor.toggle_word_wrap()
    driver.force_stop_and_relaunch()
    editor = NotebookPage(driver).tap_row("sample.md")
    assert editor.word_wrap() is (not before)


def test_format_radio_group_swaps_action_set(driver) -> None:
    editor = _open(driver)
    editor.select_format("To-Do")
    assert driver.exists(key="action_toggle_done")
    assert not driver.exists(key="action_bold")
    editor.open_format()
    assert driver.is_checked(L.FORMAT_KEYS["To-Do"])
    driver.click_by_key(L.FORMAT_KEYS["Markdown"])
    assert driver.exists(key="action_bold")
    assert not driver.exists(key="action_toggle_done")


def test_in_editor_search_panel_counts_matches(driver) -> None:
    editor = _open(driver)
    editor.search("Sample")
    texts = driver.texts_for_key(L.EDITOR_SEARCH_COUNT_KEY)
    assert any("Matches: 1" in text for text in texts), texts


if __name__ == "__main__":
    import json
    import os
    from pathlib import Path
    import run_specs

    suite_result = run_specs.run_suite(Path(__file__).stem)
    payload = run_specs.build_payload([suite_result])
    os.write(1, (json.dumps(payload, indent=2, default=str) + "\n").encode("utf-8"))
    raise SystemExit(0 if payload.get("run_status") == "PASS" else 1)
