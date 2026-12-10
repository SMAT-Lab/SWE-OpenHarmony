"""Generic fresh-install reset and public-shell preflight for Markor tests."""
from __future__ import annotations

import labels as L
from helpers import MarkorDriver, ShellContractError

PUBLIC_FIXTURE_ANCHORS = (
    "sub",
    "notes.md",
    "quicknote.md",
    "sample.md",
    "todo.todo.txt",
    "data.json",
    "notes.csv",
)


def prepare_test(driver: MarkorDriver, *, require_public_fixture: bool = True) -> None:
    driver.reset_app_data()
    driver.launch_app()
    route = driver.current_route()
    if route != L.ROUTE_MAIN:
        if not driver.is_app_running():
            raise AssertionError(
                "IMPLEMENTATION_FAILURE: app process terminated before the main surface opened"
            )
        if not driver.is_app_foreground():
            raise ShellContractError(
                "SHELL_CONTRACT_BROKEN: default ability did not keep the Markor bundle in the foreground"
            )
        raise ShellContractError(
            f"SHELL_CONTRACT_BROKEN: default ability opened {route or '<no public route>'} instead of {L.ROUTE_MAIN}"
        )
    missing_nav = [
        name for name, key in L.BOTTOM_NAV_KEYS.items()
        if not driver.exists(key=key)
    ]
    if missing_nav:
        raise ShellContractError(
            f"SHELL_CONTRACT_BROKEN: default entry lacks bottom navigation {missing_nav}"
        )
    if require_public_fixture:
        rows = driver.list_row_titles()
        missing = [name for name in PUBLIC_FIXTURE_ANCHORS if name not in rows]
        if missing:
            raise ShellContractError(
                f"SHELL_CONTRACT_BROKEN: default_files missing public rows {missing}"
            )


def seed_default_fixture(driver: MarkorDriver, *args, **kwargs) -> None:
    prepare_test(driver)


def seed_default_fixture_once(driver: MarkorDriver) -> None:
    prepare_test(driver)


def force_reseed() -> None:
    return


def poisoned_sentinel_check(driver: MarkorDriver) -> bool:
    return False


def reset_fixture_to_default(driver: MarkorDriver) -> None:
    prepare_test(driver)


def per_test_teardown(driver: MarkorDriver) -> None:
    return
