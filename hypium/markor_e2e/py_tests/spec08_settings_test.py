"""Portable settings and downstream rendering tests."""
import labels as L
from pages import MainPage, NotebookPage

TEST_TARGETS = [
    ("spec08_settings_test", "", "test_notebook_location_updates_visible_summary"),
    ("spec08_settings_test", "", "test_notebook_location_persists_after_relaunch"),
    ("spec08_settings_test", "", "test_theme_choice_persists_after_relaunch"),
    ("spec08_settings_test", "", "test_solarized_choice_updates_public_summary"),
    ("spec08_settings_test", "", "test_highlight_master_switch_persists"),
    ("spec08_settings_test", "", "test_preview_first_changes_open_mode"),
]


def _general(driver):
    return MainPage(driver).open_settings_via_default_path().open_general()


def _editor_settings(driver):
    return MainPage(driver).open_settings_via_default_path().open_editor()


def _view_settings(driver):
    return MainPage(driver).open_settings_via_default_path().open_view()


def test_notebook_location_updates_visible_summary(driver) -> None:
    settings = _general(driver)
    settings.choose(L.SETTINGS_NOTEBOOK_KEY, "Documents/notes")
    assert "Documents/notes" in settings.row_texts(L.SETTINGS_NOTEBOOK_KEY)
    assert driver.current_route() == L.ROUTE_SETTINGS


def test_notebook_location_persists_after_relaunch(driver) -> None:
    settings = _general(driver)
    settings.choose(L.SETTINGS_NOTEBOOK_KEY, "Documents/notes")
    assert driver.current_route() == L.ROUTE_SETTINGS
    driver.force_stop_and_relaunch()
    settings = MainPage(driver).open_settings_via_default_path().open_general()
    assert "Documents/notes" in settings.row_texts(L.SETTINGS_NOTEBOOK_KEY)


def test_theme_choice_persists_after_relaunch(driver) -> None:
    settings = _general(driver)
    settings.choose(L.SETTINGS_THEME_KEY, "Dark")
    assert "Dark" in settings.row_texts(L.SETTINGS_THEME_KEY)
    driver.force_stop_and_relaunch()
    settings = MainPage(driver).open_settings_via_default_path().open_general()
    assert "Dark" in settings.row_texts(L.SETTINGS_THEME_KEY)


def test_solarized_choice_updates_public_summary(driver) -> None:
    settings = _general(driver)
    theme_before = settings.row_texts(L.SETTINGS_THEME_KEY)
    settings.choose(L.SETTINGS_COLOR_KEY, "Solarized")
    assert "Solarized" in settings.row_texts(L.SETTINGS_COLOR_KEY)
    assert settings.row_texts(L.SETTINGS_THEME_KEY) == theme_before


def test_highlight_master_switch_persists(driver) -> None:
    _editor_settings(driver)
    before = driver.is_checked(L.SETTINGS_HIGHLIGHT_KEY)
    driver.click_by_key(L.SETTINGS_HIGHLIGHT_KEY)
    assert driver.is_checked(L.SETTINGS_HIGHLIGHT_KEY) is (not before)
    driver.force_stop_and_relaunch()
    MainPage(driver).open_settings_via_default_path().open_editor()
    assert driver.is_checked(L.SETTINGS_HIGHLIGHT_KEY) is (not before)


def test_preview_first_changes_open_mode(driver) -> None:
    _view_settings(driver)
    if not driver.is_checked(L.SETTINGS_PREVIEW_FIRST_KEY):
        driver.click_by_key(L.SETTINGS_PREVIEW_FIRST_KEY)
    driver.press_back()
    driver.press_back()
    main = MainPage(driver)
    main.switch_tab(L.BOTTOM_NAV_KEYS["notebook"])
    NotebookPage(driver).tap_row("sample.md")
    assert driver.exists(key=L.EDITOR_PREVIEW_SURFACE_KEY)
    assert not driver.exists(id=L.EDITOR_FIELD_ID)


def _preflight_backup_is_public_disabled_fallback(driver) -> None:
    settings = _general(driver)
    assert "Unavailable on this platform" in settings.row_texts(L.SETTINGS_BACKUP_KEY)
    assert not driver.is_enabled(key=L.SETTINGS_BACKUP_KEY)
    assert driver.current_route() == L.ROUTE_SETTINGS

def _preflight_restore_is_public_disabled_fallback(driver) -> None:
    settings = _general(driver)
    assert "Unavailable on this platform" in settings.row_texts(L.SETTINGS_RESTORE_KEY)
    assert not driver.is_enabled(key=L.SETTINGS_RESTORE_KEY)
    assert driver.current_route() == L.ROUTE_SETTINGS


if __name__ == "__main__":
    import json
    import os
    from pathlib import Path
    import run_specs

    suite_result = run_specs.run_suite(Path(__file__).stem)
    payload = run_specs.build_payload([suite_result])
    os.write(1, (json.dumps(payload, indent=2, default=str) + "\n").encode("utf-8"))
    raise SystemExit(0 if payload.get("run_status") == "PASS" else 1)
