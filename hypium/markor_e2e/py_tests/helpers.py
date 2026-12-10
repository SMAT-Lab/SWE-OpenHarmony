"""Portable Markor Hypium interaction and assertion contracts."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable

try:
    from . import labels as L
except ImportError:
    import labels as L


class FakeOracleError(AssertionError):
    """Raised when a test has no product-behavior oracle."""


class ShellContractError(AssertionError):
    """The documented public shell surface or fixture is unavailable."""


class LocatorOrSyncError(AssertionError):
    """A documented public control could not be located or acted on."""


class InfrastructureError(RuntimeError):
    """HDC, target, or app-process infrastructure failed."""


REAL_OUTCOME_DIMENSIONS = {
    "immediate_ui",
    "downstream_ui",
    "selection_state",
    "persistence_reload",
    "count_order",
    "integrity",
}


@dataclass
class OutcomeAssertion:
    dimension: str
    description: str
    evidence_getter: Callable[["MarkorDriver"], Any]
    expected_predicate: Callable[[Any], bool]

    def __post_init__(self) -> None:
        if self.dimension not in REAL_OUTCOME_DIMENSIONS:
            raise FakeOracleError(f"unsupported outcome dimension: {self.dimension}")

    def evaluate(self, driver: "MarkorDriver") -> None:
        actual = self.evidence_getter(driver)
        if not self.expected_predicate(actual):
            raise AssertionError(f"{self.description}: got {actual!r}")


class MarkorDriver:
    """Public UI-only driver contract.

    The evaluator may clear app data as generic infrastructure, but it must not
    read or write candidate-private files, preference stores, or hidden nodes.
    """

    def launch_app(self, route: str = L.ROUTE_MAIN) -> None:
        raise NotImplementedError

    def force_stop_and_relaunch(self, route: str = L.ROUTE_MAIN) -> None:
        raise NotImplementedError

    def reset_app_data(self) -> None:
        raise NotImplementedError

    def is_app_running(self) -> bool:
        raise NotImplementedError

    def is_app_foreground(self) -> bool:
        return self.is_app_running()

    def press_back(self) -> None:
        raise NotImplementedError

    def current_route(self) -> str:
        raise NotImplementedError

    def current_title(self) -> str:
        raise NotImplementedError

    def click_by_key(self, key: str) -> None:
        raise NotImplementedError

    def click_by_text(self, text: str) -> None:
        raise NotImplementedError

    def click_by_text_within_key(self, parent_key: str, text: str) -> None:
        raise NotImplementedError

    def click_row_by_title(self, title: str) -> None:
        raise NotImplementedError

    def click_by_id(self, arkid: str) -> None:
        raise NotImplementedError

    def long_click_by_key(self, key: str) -> None:
        raise NotImplementedError

    def long_click_by_text(self, text: str) -> None:
        raise NotImplementedError

    def long_click_row_by_title(self, title: str) -> None:
        raise NotImplementedError

    def set_text_by_id(self, arkid: str, text: str) -> None:
        raise NotImplementedError

    def set_text_by_key(self, key: str, text: str) -> None:
        raise NotImplementedError

    def get_text_by_id(self, arkid: str) -> str:
        raise NotImplementedError

    def is_checked(self, key: str) -> bool:
        raise NotImplementedError

    def is_selected(self, key: str) -> bool:
        raise NotImplementedError

    def is_enabled(self, *, key: str = "", text: str = "", id: str = "") -> bool:
        raise NotImplementedError

    def exists(self, *, key: str = "", text: str = "", id: str = "") -> bool:
        raise NotImplementedError

    def list_row_titles(self, list_id: str = L.NOTEBOOK_ROW_LIST_ID) -> list[str]:
        raise NotImplementedError

    def list_row_count(self, list_id: str = L.NOTEBOOK_ROW_LIST_ID) -> int:
        return len(self.list_row_titles(list_id))

    def visible_texts(self) -> list[str]:
        raise NotImplementedError

    def texts_for_key(self, key: str) -> list[str]:
        raise NotImplementedError

    def editor_text(self) -> str:
        return self.get_text_by_id(L.EDITOR_FIELD_ID)

    def set_editor_text(self, text: str) -> None:
        self.set_text_by_id(L.EDITOR_FIELD_ID, text)

    def set_cursor_line(self, line_index: int) -> None:
        raise NotImplementedError

    def action_button_in_toolbar(self, key_id: str) -> bool:
        return self.exists(key=key_id)

    def click_action_button(self, key_id: str) -> None:
        self.click_by_key(key_id)

    def long_click_action_button(self, key_id: str) -> None:
        self.long_click_by_key(key_id)

    def selection_count(self) -> tuple[int, int]:
        raise NotImplementedError


def assert_outcome(driver: MarkorDriver, *assertions: OutcomeAssertion) -> None:
    if not assertions:
        raise FakeOracleError("at least one product-behavior assertion is required")
    for assertion in assertions:
        assertion.evaluate(driver)


def editor_text_matches(
    predicate: Callable[[str], bool],
    description: str = "editor text",
    dimension: str = "immediate_ui",
) -> OutcomeAssertion:
    return OutcomeAssertion(dimension, description, lambda d: d.editor_text(), predicate)


def check_state_is(key: str, expected: bool) -> OutcomeAssertion:
    return OutcomeAssertion(
        "selection_state",
        f"{key} checked state",
        lambda d: d.is_checked(key),
        lambda value: value is expected,
    )


def nav_selected_is(key: str) -> OutcomeAssertion:
    return OutcomeAssertion(
        "selection_state",
        f"{key} selected",
        lambda d: d.is_selected(key),
        lambda value: value is True,
    )


def route_is(route: str) -> OutcomeAssertion:
    return OutcomeAssertion(
        "downstream_ui",
        f"current route is {route}",
        lambda d: d.current_route(),
        lambda value: value == route,
    )


def list_titles_match(predicate: Callable[[list[str]], bool], description: str) -> OutcomeAssertion:
    return OutcomeAssertion(
        "count_order",
        description,
        lambda d: d.list_row_titles(),
        predicate,
    )


def list_titles_contain(name: str) -> OutcomeAssertion:
    return list_titles_match(lambda rows: name in rows, f"notebook contains {name}")


def list_titles_exclude(name: str) -> OutcomeAssertion:
    return list_titles_match(lambda rows: name not in rows, f"notebook excludes {name}")


def text_contains(value: str) -> Callable[[str], bool]:
    return lambda text: value in text


def text_equals(value: str) -> Callable[[str], bool]:
    return lambda text: text == value
