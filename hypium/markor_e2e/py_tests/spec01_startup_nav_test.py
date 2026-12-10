"""Portable tests for startup, intro, permission, and bottom navigation."""
import labels as L
from helpers import assert_outcome, nav_selected_is, route_is
from pages import MainPage

TEST_TARGETS = [
    ("spec01_startup_nav_test", "", "test_cold_start_honours_todo_start_tab"),
    ("spec01_startup_nav_test", "", "test_intro_done_routes_permission_and_returns_main"),
]


def _preflight_cold_start_route_is_main_not_placeholder(driver) -> None:
    assert_outcome(
        driver,
        route_is(L.ROUTE_MAIN),
        nav_selected_is(L.BOTTOM_NAV_KEYS["notebook"]),
    )
    assert driver.exists(key=L.FAB_NEW_KEY), "Notebook must expose the create control"


def test_cold_start_honours_todo_start_tab(driver) -> None:
    assert_outcome(
        driver,
        route_is(L.ROUTE_MAIN),
        nav_selected_is(L.BOTTOM_NAV_KEYS["notebook"]),
    )
    assert driver.exists(key=L.FAB_NEW_KEY), "Default start tab must be Notebook"
    settings = MainPage(driver).open_settings_via_default_path().open_general()
    settings.choose(L.SETTINGS_START_TAB_KEY, "To-Do")
    driver.force_stop_and_relaunch()
    assert_outcome(driver, nav_selected_is(L.BOTTOM_NAV_KEYS["todo"]))
    assert not driver.exists(key=L.FAB_NEW_KEY), "To-Do must not expose the Notebook FAB"
    driver.click_by_key(L.BOTTOM_NAV_KEYS["notebook"])
    assert driver.exists(key=L.FAB_NEW_KEY), "Notebook must restore the FAB"


def test_intro_done_routes_permission_and_returns_main(driver) -> None:
    intro = MainPage(driver).open_intro_via_default_path()
    intro.complete()
    assert_outcome(driver, route_is(L.ROUTE_PERMISSION))
    assert driver.exists(key=L.PERMISSION_OK_KEY), "Permission gate must expose OK"
    driver.click_by_key(L.PERMISSION_OK_KEY)
    assert_outcome(driver, route_is(L.ROUTE_MAIN))


if __name__ == "__main__":
    import json
    import os
    from pathlib import Path
    import run_specs

    suite_result = run_specs.run_suite(Path(__file__).stem)
    payload = run_specs.build_payload([suite_result])
    os.write(1, (json.dumps(payload, indent=2, default=str) + "\n").encode("utf-8"))
    raise SystemExit(0 if payload.get("run_status") == "PASS" else 1)
