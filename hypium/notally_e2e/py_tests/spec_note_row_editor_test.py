# -*- coding: utf-8 -*-
"""Strong Notally tests for opening saved note rows into editors."""
import os
import sys
import unittest

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
PACKAGE_ROOT = os.path.dirname(THIS_DIR)
TOP_ROOT = os.path.dirname(PACKAGE_ROOT)
for _path in (TOP_ROOT, PACKAGE_ROOT, THIS_DIR):
    if _path not in sys.path:
        sys.path.insert(0, _path)

from hypium import UiDriver
import cleanup
import labels as L
from pages import Pages, key, text

_SN = os.environ.get("TARGET_DEVICE")


def _driver():
    return UiDriver.connect(device_sn=_SN) if _SN else UiDriver.connect()


class NoteRowEditorTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.driver = _driver()

    def tearDown(self):
        Pages(self.driver).force_stop()

    def _reset_seed(self):
        cleanup.reset_to_seed(self.driver)

    def _tap_key(self, key_name):
        if key_name == "note_card_alpha":
            try:
                self.driver.touch(key(key_name))
            except Exception:
                self.driver.touch(text(L.SAMPLE_TEXT_TITLE))
        elif key_name == "note_card_groceries":
            try:
                self.driver.touch(key(key_name))
            except Exception:
                self.driver.touch(text(self.current_seeded_list_title))
        else:
            self.driver.touch(key(key_name))
        Pages(self.driver).wait(0.5)

    def _long_key(self, key_name):
        if key_name == "note_card_alpha":
            try:
                self.driver.long_click(key(key_name))
            except Exception:
                self.driver.long_click(text(L.SAMPLE_TEXT_TITLE))
        else:
            self.driver.long_click(key(key_name))
        Pages(self.driver).wait(0.6)

    def _assert_key(self, key_name, timeout=5):
        Pages(self.driver).wait_for_selector(key(key_name), timeout=timeout)

    def _assert_text(self, value, timeout=2):
        Pages(self.driver).wait_for_selector(text(value), timeout=timeout)

    def _assert_no_text(self, value):
        self.assertFalse(Pages(self.driver).exists_selector(text(value)), "unexpected visible text: %s" % value)

    def _seeded_list_title(self):
        for value in (L.SAMPLE_LIST_TITLE, "Hypium Checklist"):
            if Pages(self.driver).exists_selector(text(value)):
                return value
        return L.SAMPLE_LIST_TITLE

    def _open_seeded_checklist_editor(self):
        self._reset_seed()
        self.current_seeded_list_title = self._seeded_list_title()
        self._assert_text(self.current_seeded_list_title)
        self._tap_key("note_card_groceries")
        self._assert_key("editor_title")
        self._assert_key("list_item_input")
        self._assert_key("add_item_button")

    def test_text_note_row_opens_saved_note_in_editor(self):
        self._reset_seed()
        self._assert_text(L.SAMPLE_TEXT_TITLE)

        self._tap_key("note_card_alpha")

        self._assert_key("editor_title")
        self._assert_key("editor_note_body")
        self._assert_text(L.SAMPLE_TEXT_TITLE)
        self._assert_text(L.SAMPLE_TEXT_BODY)
        self._assert_no_text("Feature unavailable")

    def test_checklist_row_opens_saved_items_in_list_editor(self):
        self._open_seeded_checklist_editor()
        self._assert_text(self.current_seeded_list_title)
        self._assert_text(L.SAMPLE_LIST_ITEM_A)
        self._assert_text(L.SAMPLE_LIST_ITEM_B)
        self._assert_no_text("Feature unavailable")

    def test_selected_note_pin_keeps_action_mode_without_unsupported_fallback(self):
        self._reset_seed()
        self._assert_text(L.SAMPLE_TEXT_TITLE)

        self._long_key("note_card_alpha")
        self._assert_key("action_pin")
        self._assert_key("action_more")
        self._tap_key("action_pin")

        self._assert_no_text("Feature unavailable")
        self._assert_key("action_pin")
        self._assert_key("action_more")

    def test_saved_checklist_title_edit_persists_to_list(self):
        self._open_seeded_checklist_editor()
        title = self.driver.find_component(key("editor_title"))
        self.assertIsNotNone(title, "editor title input missing")
        if hasattr(title, "input_text"):
            title.input_text("Renamed Checklist")
        else:
            title.inputText("Renamed Checklist")
        Pages(self.driver).wait(0.4)
        self._tap_key("editor_back_save")

        self._assert_text("Renamed Checklist")
        self._assert_no_text(self.current_seeded_list_title)

    def test_saved_checklist_01_row_opens_list_editor(self):
        self._open_seeded_checklist_editor()
        self._assert_no_text("Feature unavailable")

    def test_saved_checklist_02_editor_binds_existing_title_and_controls(self):
        self._open_seeded_checklist_editor()
        self._assert_text(self.current_seeded_list_title)
        self._assert_text(L.SAMPLE_LIST_ITEM_A)
        self._assert_text(L.SAMPLE_LIST_ITEM_B)

    def test_saved_checklist_03_title_edit_persists_to_notes(self):
        self._open_seeded_checklist_editor()
        title = self.driver.find_component(key("editor_title"))
        self.assertIsNotNone(title, "editor title input missing")
        if hasattr(title, "input_text"):
            title.input_text("Renamed Checklist")
        else:
            title.inputText("Renamed Checklist")
        Pages(self.driver).wait(0.4)
        self._tap_key("editor_back_save")
        self._assert_text("Renamed Checklist")
        self._assert_no_text(self.current_seeded_list_title)


class ActionModeBehaviorTest(unittest.TestCase):
    """Action-mode outcomes for notally_006, isolated from checklist editing."""

    @classmethod
    def setUpClass(cls):
        cls.driver = _driver()

    def tearDown(self):
        Pages(self.driver).force_stop()

    def _fresh(self):
        return cleanup.reset_to_seed(self.driver, ensure_label=False)

    def _select(self, card_key):
        self._fresh()
        Pages(self.driver).long_press_key(card_key)
        Pages(self.driver).wait_for_selector(key('action_pin'), timeout=3)

    def _action(self, action_key):
        Pages(self.driver).tap_key('action_more')
        Pages(self.driver).wait_for_selector(key('action_overflow_menu'), timeout=3)
        Pages(self.driver).tap_key(action_key)

    def _assert_text_order(self, upper, lower):
        pages = Pages(self.driver)
        upper_bounds = pages.bounds_for_text(upper, timeout=3)
        lower_bounds = pages.bounds_for_text(lower, timeout=3)
        self.assertLess(
            (upper_bounds.top + upper_bounds.bottom) // 2,
            (lower_bounds.top + lower_bounds.bottom) // 2,
            '%s should appear above %s' % (upper, lower),
        )

    def _visible_count(self, label):
        return len(self.driver.find_all_components(text(label)) or [])

    def _distinct_row_centers(self, label):
        centers = set()
        for component in self.driver.find_all_components(text(label)) or []:
            bounds = component.getBounds()
            centers.add((bounds.top + bounds.bottom) // 2)
        return centers

    def _paired_content_row_count(self, title, body):
        title_bounds = [
            component.getBounds()
            for component in self.driver.find_all_components(text(title)) or []
        ]
        body_bounds = [
            component.getBounds()
            for component in self.driver.find_all_components(text(body)) or []
        ]
        self.assertEqual(
            len(title_bounds), len(body_bounds),
            'copied title/body counts do not describe complete public rows',
        )
        title_centers = sorted((bounds.top + bounds.bottom) // 2 for bounds in title_bounds)
        body_centers = sorted((bounds.top + bounds.bottom) // 2 for bounds in body_bounds)
        if len(title_centers) > 1:
            pair_gaps = [abs(title_y - body_y) for title_y, body_y in zip(title_centers, body_centers)]
            row_centers = sorted((title_y + body_y) // 2 for title_y, body_y in zip(title_centers, body_centers))
            row_separation = min(
                row_centers[index + 1] - row_centers[index]
                for index in range(len(row_centers) - 1)
            )
            self.assertLess(
                max(pair_gaps), row_separation,
                'copied title and body were not colocated in distinct public card rows',
            )
        return len(title_centers)

    def test_action_mode_01_long_press_enters_selection(self):
        self._select('note_card_alpha')
        Pages(self.driver).wait_for_selector(text('1'), timeout=3)
        Pages(self.driver).wait_for_selector(key('action_more'), timeout=3)
        Pages(self.driver).wait_for_selector(text(L.SAMPLE_LIST_TITLE), timeout=3)

    def test_action_mode_02_row_taps_update_selected_count(self):
        self._select('note_card_alpha')
        self.driver.touch(key('note_card_groceries'))
        Pages(self.driver).wait(0.4)
        Pages(self.driver).wait_for_selector(text('2'), timeout=3)
        self.driver.touch(key('note_card_alpha'))
        Pages(self.driver).wait(0.4)
        Pages(self.driver).wait_for_selector(text('1'), timeout=3)

    def test_action_mode_03_close_clears_selection(self):
        self._select('note_card_alpha')
        self.driver.touch(key('toolbar_nav'))
        Pages(self.driver).wait(0.4)
        self.assertFalse(Pages(self.driver).exists_selector(key('action_pin')),
                         'selection toolbar remained visible after close')
        self.driver.touch(key('note_card_alpha'))
        Pages(self.driver).wait(0.4)
        Pages(self.driver).wait_for_selector(key('editor_title'), timeout=3)

    def test_action_mode_04_pin_reorders_and_persists(self):
        self._select('note_card_groceries')
        Pages(self.driver).tap_key('action_pin')
        Pages(self.driver).tap_key('toolbar_nav')
        self._assert_text_order(L.SAMPLE_LIST_TITLE, L.SAMPLE_TEXT_TITLE)
        Pages(self.driver).relaunch_existing()
        Pages(self.driver).assert_on_notes()
        self._assert_text_order(L.SAMPLE_LIST_TITLE, L.SAMPLE_TEXT_TITLE)

    def test_action_mode_05_copy_is_distinct_and_persistent(self):
        self._select('note_card_alpha')
        before_title_count = self._visible_count(L.SAMPLE_TEXT_TITLE)
        before_body_count = self._visible_count(L.SAMPLE_TEXT_BODY)
        self.assertEqual(
            self._paired_content_row_count(L.SAMPLE_TEXT_TITLE, L.SAMPLE_TEXT_BODY),
            before_body_count,
            'seeded title and body were not bound to complete public note rows',
        )
        self._action('action_menu_make_copy')
        Pages(self.driver).wait_for_selector(key('note_card_alpha'), timeout=3)
        after_title_count = self._visible_count(L.SAMPLE_TEXT_TITLE)
        after_body_count = self._visible_count(L.SAMPLE_TEXT_BODY)
        self.assertEqual(
            after_title_count, before_title_count + 1,
            'copy must add exactly one row with the original title',
        )
        self.assertEqual(
            after_body_count, before_body_count + 1,
            'copy must add exactly one distinct row with the original content',
        )
        self.assertEqual(
            self._paired_content_row_count(L.SAMPLE_TEXT_TITLE, L.SAMPLE_TEXT_BODY),
            after_body_count,
            'copied title/body content was not rendered in complete distinct note rows',
        )
        self.assertFalse(Pages(self.driver).exists_selector(key('action_pin')),
                         'copy should exit action mode')
        Pages(self.driver).relaunch_existing()
        Pages(self.driver).assert_on_notes()
        Pages(self.driver).wait_for_selector(key('note_card_alpha'), timeout=3)
        self.assertEqual(
            self._visible_count(L.SAMPLE_TEXT_TITLE), after_title_count,
            'the copied title or original title did not persist after relaunch',
        )
        self.assertEqual(
            self._visible_count(L.SAMPLE_TEXT_BODY), after_body_count,
            'the single copied row did not persist after relaunch',
        )
        self.assertEqual(
            self._paired_content_row_count(L.SAMPLE_TEXT_TITLE, L.SAMPLE_TEXT_BODY),
            after_body_count,
            'persisted copied title/body is not bound to a distinct public row',
        )


if __name__ == "__main__":
    unittest.main()
