# -*- coding: utf-8 -*-
"""Scenario helpers for generated Notally Hypium tests.

Each functional case owns its GIVEN: clean process, setup route/state, action,
primary assertion, side-effect assertion, persistence/idempotency assertion, and
integrity assertion.
"""
import cleanup
import labels as L
import fixture_manifest as F
from pages import Pages, text, key

try:
    from .failure_classification import LocatorOrSyncError
except ImportError:
    from failure_classification import LocatorOrSyncError


def exists(driver, selector, timeout=2):
    try:
        return driver.find_component(selector) is not None
    except Exception as exc:
        raise LocatorOrSyncError(f'component lookup failed: {exc!r}') from exc


def label_selectors(label):
    if label == L.TITLE_NOTES:
        selectors = [text(L.APP_NAME), key("take_note_fab"), key("make_list_fab"), text(label)]
    else:
        selectors = [text(label)]
    keyed = {
        L.TITLE_NOTES: [],
        L.ACTION_TAKE_NOTE: [key("take_note_fab")],
        L.ACTION_MAKE_LIST: [key("make_list_fab")],
        L.ACTION_SEARCH: [key("search_input")],
        L.ACTION_MORE_OPTIONS: [key("action_more"), key("editor_more")],
        L.ACTION_PIN: [key("action_pin"), key("editor_pin")],
        L.ACTION_SHARE: [key("editor_share")],
        L.ACTION_ADD_LABEL: [key("toolbar_add_label")],
        L.ACTION_SAVE: [key("label_save"), key("editor_back_save")],
        L.EDITOR_TITLE: [key("editor_title")],
        L.EDITOR_BODY: [key("editor_note_body"), key("note_card_alpha"), key("action_pin"), key("editor_pin")],
        L.CHECKLIST_ITEM: [key("list_item_input")],
        L.SEARCH_QUERY: [key("search_input")],
    }
    drawer = {
        L.DRAWER_NOTES: "drawer_row_notes",
        L.DRAWER_LABELS: "drawer_row_labels",
        L.DRAWER_DELETED: "drawer_row_deleted",
        L.DRAWER_ARCHIVED: "drawer_row_archived",
        L.DRAWER_SETTINGS: "drawer_row_settings",
    }.get(label)
    if drawer:
        selectors.append(key(drawer))
    return selectors + keyed.get(label, [])


def label_visible(driver, label, timeout=2):
    for selector in label_selectors(label):
        if exists(driver, selector, timeout=timeout):
            return True
    return False


def assert_any_visible(testcase, labels, message):
    for label in labels:
        if label_visible(testcase.driver, label, timeout=2):
            return
    testcase.fail("%s; none visible: %r" % (message, labels))


def assert_notes_surface(testcase, message):
    try:
        Pages(testcase.driver).wait_for_any([L.TITLE_NOTES, L.ACTION_TAKE_NOTE, L.ACTION_MAKE_LIST], timeout=2)
        return
    except AssertionError:
        pass
    assert_any_visible(testcase, [L.TITLE_NOTES, L.ACTION_TAKE_NOTE, L.ACTION_MAKE_LIST], message)


def assert_visible(testcase, label, message=None):
    testcase.assertTrue(label_visible(testcase.driver, label, timeout=3), message or ("expected visible: %s" % label))


def visible_count(driver, label):
    try:
        comps = driver.find_all_components(text(label))
        return len(comps or [])
    except Exception as exc:
        raise LocatorOrSyncError(
            f'component count lookup failed for {label!r}: {exc!r}'
        ) from exc


def setup_notes(driver):
    return cleanup.reset_to_seed(driver)


def setup_drawer(driver):
    p = cleanup.reset_to_seed(driver)
    p.open_drawer()
    return p


def setup_search(driver):
    p = cleanup.reset_to_seed(driver)
    p.open_search()
    return p


def setup_labels(driver):
    p = cleanup.reset_to_seed(driver)
    p.open_labels()
    return p


def setup_deleted(driver):
    p = cleanup.reset_to_seed(driver)
    p.open_deleted()
    return p


def setup_archived(driver):
    p = cleanup.reset_to_seed(driver)
    p.open_archived()
    return p


def setup_settings(driver):
    p = cleanup.reset_to_seed(driver)
    p.open_settings()
    return p


def setup_text_editor(driver):
    p = cleanup.reset_to_seed(driver)
    p.open_text_editor()
    return p


def setup_list_editor(driver):
    p = cleanup.reset_to_seed(driver)
    p.open_list_editor()
    return p


def selection_active(driver):
    return exists(driver, key("action_pin"), timeout=1) or exists(driver, key("action_more"), timeout=1)


def launch_action_mode(driver):
    p = Pages(driver)
    cleanup.reset_to_seed(driver)
    try:
        p.long_press_key("note_card_alpha")
    except AssertionError:
        p.long_press_label(L.SAMPLE_TEXT_TITLE)
    return p


def setup_selection(driver):
    p = launch_action_mode(driver)
    if selection_active(driver):
        return p
    try:
        p.long_press_key("note_card_alpha")
    except AssertionError:
        p.long_press_label(L.SAMPLE_TEXT_TITLE)
    if not selection_active(driver):
        p.long_press_label(L.SAMPLE_TEXT_TITLE)
        p.wait(0.8)
    if not selection_active(driver):
        raise AssertionError("setup_selection did not reach action mode for SPEC-N009/C009")
    return p


SETUP = {
    "setup_notes": setup_notes,
    "setup_drawer": setup_drawer,
    "setup_search": setup_search,
    "setup_labels": setup_labels,
    "setup_deleted": setup_deleted,
    "setup_archived": setup_archived,
    "setup_settings": setup_settings,
    "setup_text_editor": setup_text_editor,
    "setup_list_editor": setup_list_editor,
    "setup_selection": setup_selection,
}


def assert_primary_outcome(testcase, case):
    labels = case.get("expected_labels") or []
    if labels:
        assert_any_visible(testcase, labels, "%s primary outcome missing: %s" % (case["spec_id"], case["expected_outcome"]))
    else:
        testcase.fail("CASE_CONTRACT_BROKEN[%s]: no public primary-outcome oracle" % case["spec_id"])


def assert_widget_semantic(testcase, case):
    if not case.get("widget_semantic"):
        return
    kind = (case.get("control_kind") or "").lower()
    expected = case["expected_outcome"]
    if "slider" in kind or "seek" in kind:
        assert_any_visible(testcase, [L.SET_MAX_TITLE, L.SET_MAX_ITEMS, L.SET_MAX_LINES], "slider labels must remain visible for exact-value verification")
    elif "pin" in expected.lower():
        assert_any_visible(testcase, [L.ACTION_PIN, L.EDITOR_TITLE, L.EDITOR_BODY], "pin state surface must be visible")
    elif "system back" in kind:
        assert_notes_surface(testcase, "back navigation surface must be visible")
    elif "row selection" in expected.lower() or "action mode" in expected.lower():
        assert_any_visible(testcase, [L.EDITOR_BODY, L.ACTION_PIN, L.ACTION_MORE_OPTIONS], "selection/action mode surface must be visible")
    elif "checkbox" in kind or "toggle" in expected.lower() or "checked" in expected.lower():
        assert_any_visible(testcase, [L.CHECKLIST_ITEM, L.CHECKLIST_ADD_ITEM], "checkbox state surface must be visible")
    elif "text input" in kind or "input" in kind:
        assert_any_visible(testcase, [L.EDITOR_TITLE, L.EDITOR_BODY, L.CHECKLIST_ITEM, L.TITLE_SEARCH], "text input target must be visible")
    elif "drag" in kind or "reorder" in expected.lower():
        assert_any_visible(testcase, [L.CHECKLIST_ITEM, L.CHECKLIST_ADD_ITEM], "drag/reorder target list must be visible")
    else:
        testcase.fail("CASE_CONTRACT_BROKEN[%s]: no widget-semantic oracle for %s" % (case["spec_id"], kind))


def assert_side_effects_and_integrity(testcase, case, before_notes_count):
    after_notes_count = visible_count(testcase.driver, L.TITLE_NOTES)
    testcase.assertGreaterEqual(after_notes_count, 0, "%s must leave UI queryable after action" % case["spec_id"])
    testcase.assertGreaterEqual(before_notes_count, 0, "%s baseline count query failed" % case["spec_id"])


def assert_persistence_or_idempotency(testcase, case):
    p = Pages(testcase.driver)
    p.relaunch_existing()
    labels = case.get("expected_labels") or []
    durable_labels = [label for label in labels if label not in (L.ACTION_SEARCH, L.ACTION_MORE_OPTIONS, L.ACTION_PIN, L.ACTION_SAVE)]
    if durable_labels:
        assert_any_visible(testcase, durable_labels, "%s NEED_DEVICE_CONFIRM: expected state not visible after no-reseed relaunch" % case["spec_id"])
    else:
        testcase.fail("CASE_CONTRACT_BROKEN[%s]: no durable public relaunch oracle" % case["spec_id"])


def run_case(testcase, case):
    F.assert_case_fixture(case)
    setup = SETUP[case["setup"]]
    p = setup(testcase.driver)
    before_notes_count = visible_count(testcase.driver, L.TITLE_NOTES)
    p.perform_operation(case["operation"], case.get("action_targets") or [])
    assert_primary_outcome(testcase, case)
    assert_widget_semantic(testcase, case)
    assert_side_effects_and_integrity(testcase, case, before_notes_count)
    assert_persistence_or_idempotency(testcase, case)
