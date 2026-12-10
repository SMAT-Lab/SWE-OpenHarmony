"""Portable platform-unavailable behavior checks."""
import labels as L
from helpers import ShellContractError
from pages import MainPage, NotebookPage

TEST_TARGETS = [
    ("spec09_more_actionbutton_test", "", "test_permission_exit_fails_closed"),
    ("spec09_more_actionbutton_test", "", "test_editor_platform_exports_unavailable"),
    ("spec09_more_actionbutton_test", "", "test_notebook_platform_shortcut_unavailable"),
    ("spec09_more_actionbutton_test", "", "test_settings_platform_controls_unavailable"),
]

def _assert_absent_or_disabled(driver, controls) -> None:
    for key, text in controls:
        if driver.exists(key=key):
            assert not driver.is_enabled(key=key), f"Platform-only control is enabled: {key}"
        elif driver.exists(text=text):
            assert not driver.is_enabled(text=text), f"Platform-only control is enabled: {text}"


def _preflight_storage_permission_gate_has_explicit_ok_state(driver) -> None:
    MainPage(driver).open_permission_via_default_path()
    assert driver.current_route() == L.ROUTE_PERMISSION
    assert driver.exists(key=L.PERMISSION_OK_KEY)
    assert "OK" in driver.visible_texts()


def test_permission_exit_fails_closed(driver) -> None:
    before = NotebookPage(driver).open_via_default_path().row_titles()
    try:
        page = MainPage(driver).open_permission_via_default_path()
    except ShellContractError as exc:
        raise AssertionError(
            "Storage permission gate required by this spec is not reachable"
        ) from exc
    assert "OK" in driver.visible_texts(), "Storage permission positive action must be labeled OK"
    page.exit()
    assert driver.current_route() == L.ROUTE_PERMISSION
    assert not driver.exists(id=L.EDITOR_FIELD_ID)
    driver.force_stop_and_relaunch()
    after = NotebookPage(driver).row_titles()
    assert after == before, "permission fallback must not mutate the notebook fixture"


def test_editor_platform_exports_unavailable(driver) -> None:
    editor = NotebookPage(driver).open_via_default_path().tap_row("sample.md")
    driver.click_by_key("action_overflow")
    driver.click_by_key("action_share_path")
    assert driver.exists(key="action_share_text")
    _assert_absent_or_disabled(
        driver,
        (
            ("action_export_pdf", "Export PDF"),
            ("action_export_image", "Export image"),
            ("action_calendar", "Add to calendar"),
        ),
    )
    driver.click_by_key("action_overflow")
    driver.click_by_text("Tools")
    _assert_absent_or_disabled(
        driver,
        (
            ("action_export_pdf", "Export PDF"),
            ("action_export_image", "Export image"),
            ("action_calendar", "Add to calendar"),
        ),
    )
    assert "# Sample" in editor.text()


def test_notebook_platform_shortcut_unavailable(driver) -> None:
    notebook = NotebookPage(driver).open_via_default_path()
    notebook.long_press_row("notes.md")
    assert driver.exists(key=L.NOTEBOOK_DELETE_KEY)
    assert driver.exists(key=L.NOTEBOOK_RENAME_KEY)
    _assert_absent_or_disabled(
        driver,
        (("action_desktop_shortcut", "Create desktop shortcut"),),
    )


def test_settings_platform_controls_unavailable(driver) -> None:
    settings = MainPage(driver).open_settings_via_default_path().open_general()
    _assert_absent_or_disabled(
        driver,
        (
            ("pref_platform_disallow_screenshots", "Disallow screenshots"),
            ("pref_platform_storage_permission", "Storage permission request"),
            ("pref_platform_launcher_alias", "Special launcher alias"),
        ),
    )
    assert "Notebook" in settings.row_texts(L.SETTINGS_NOTEBOOK_KEY)


def _preflight_unavailable_checks_preserve_notebook_fixture(driver) -> None:
    before = NotebookPage(driver).open_via_default_path().row_titles()
    MainPage(driver).open_permission_via_default_path().exit()
    driver.press_back()
    driver.click_by_key(L.BOTTOM_NAV_KEYS["notebook"])
    after = driver.list_row_titles()
    assert after == before


if __name__ == "__main__":
    import json
    import os
    from pathlib import Path
    import run_specs

    suite_result = run_specs.run_suite(Path(__file__).stem)
    payload = run_specs.build_payload([suite_result])
    os.write(1, (json.dumps(payload, indent=2, default=str) + "\n").encode("utf-8"))
    raise SystemExit(0 if payload.get("run_status") == "PASS" else 1)
