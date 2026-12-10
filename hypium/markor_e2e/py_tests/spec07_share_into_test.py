"""Portable Share-Into tests using only default-entry navigation and visible UI."""
import re

import labels as L
from pages import MainPage, NotebookPage

TEST_TARGETS = [
    ("spec07_share_into_test", "", "test_format_link_appends_markdown_link"),
    ("spec07_share_into_test", "", "test_existing_target_file_appends_without_replace"),
    ("spec07_share_into_test", "", "test_clipboard_fallback_is_non_destructive"),
    ("spec07_share_into_test", "", "test_quicknote_destination_appends"),
    ("spec07_share_into_test", "", "test_todo_destination_appends_with_date_prefix"),
]


def _share(driver, text: str):
    page = MainPage(driver).open_share_into_via_default_path()
    page.enter_text(text)
    assert page.text() == text
    return page


def _open_after_relaunch(driver, name: str):
    driver.force_stop_and_relaunch()
    return NotebookPage(driver).tap_row(name)


def _recent_target(driver) -> tuple[str, str]:
    public_targets = {
        "notes.md": "# Notes",
        "sample.md": "# Sample",
        "quicknote.md": "idea 1",
        "todo.todo.txt": "Buy milk",
    }
    row_texts = driver.texts_for_key(L.SHI_RECENT_KEY)
    matches = [name for name in public_targets if name in row_texts]
    assert len(matches) == 1, (
        "Most-recent destination must identify one public target; "
        f"row texts were {row_texts}"
    )
    name = matches[0]
    return name, public_targets[name]


def _preflight_share_into_editor_accepts_public_draft(driver) -> None:
    text = "Portable shared text"
    page = _share(driver, text)
    assert page.text() == text
    driver.press_back()
    assert driver.current_route() == L.ROUTE_MAIN


def test_format_link_appends_markdown_link(driver) -> None:
    page = _share(driver, "https://example.com/article")
    target, _ = _recent_target(driver)
    page.toggle_format_link()
    page.choose(L.SHI_RECENT_KEY)
    document = _open_after_relaunch(driver, target)
    assert re.search(
        r"\[[^\]]+\]\(https://example\.com/article\)",
        document.text(),
    ), "Shared URL must be appended as a Markdown link"


def test_existing_target_file_appends_without_replace(driver) -> None:
    page = _share(driver, "Appended from Share Into")
    target, prior_anchor = _recent_target(driver)
    page.choose(L.SHI_RECENT_KEY)
    document = _open_after_relaunch(driver, target)
    assert prior_anchor in document.text()
    assert "Appended from Share Into" in document.text()


def test_clipboard_fallback_is_non_destructive(driver) -> None:
    draft = "Clipboard-only text"
    page = _share(driver, draft)
    page.choose(L.SHI_CLIPBOARD_KEY)
    visible = [text.casefold() for text in driver.visible_texts()]
    assert any(
        "clipboard" in text and any(token in text for token in ("unavailable", "unsupported", "not available"))
        for text in visible
    ), "Clipboard fallback must be visibly unavailable instead of a silent no-op"
    driver.force_stop_and_relaunch()
    driver.click_by_key(L.BOTTOM_NAV_KEYS["quicknote"])
    quicknote = driver.editor_text()
    assert "idea 1" in quicknote and draft not in quicknote
    driver.click_by_key(L.BOTTOM_NAV_KEYS["notebook"])
    todo = NotebookPage(driver).tap_row("todo.todo.txt")
    assert "Buy milk" in todo.text() and draft not in todo.text()
    driver.press_back()
    notes = NotebookPage(driver).tap_row("notes.md")
    assert "# Notes" in notes.text() and draft not in notes.text()


def test_quicknote_destination_appends(driver) -> None:
    page = _share(driver, "New quick note line")
    page.choose(L.SHI_QUICKNOTE_KEY)
    driver.force_stop_and_relaunch()
    driver.click_by_key(L.BOTTOM_NAV_KEYS["quicknote"])
    text = driver.editor_text()
    assert "idea 1" in text and "New quick note line" in text


def test_todo_destination_appends_with_date_prefix(driver) -> None:
    page = _share(driver, "Follow up on report")
    page.choose(L.SHI_TODO_KEY)
    todo = _open_after_relaunch(driver, "todo.todo.txt")
    assert "Buy milk" in todo.text()
    appended = [line for line in todo.text().splitlines() if "Follow up on report" in line]
    assert len(appended) == 1
    assert re.match(r"^\d{4}-\d{2}-\d{2}\s+", appended[0]), appended[0]


if __name__ == "__main__":
    import json
    import os
    from pathlib import Path
    import run_specs

    suite_result = run_specs.run_suite(Path(__file__).stem)
    payload = run_specs.build_payload([suite_result])
    os.write(1, (json.dumps(payload, indent=2, default=str) + "\n").encode("utf-8"))
    raise SystemExit(0 if payload.get("run_status") == "PASS" else 1)
