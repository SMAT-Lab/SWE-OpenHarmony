# -*- coding: utf-8 -*-
"""Strong Notally tests for deleted-folder lifecycle behavior."""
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
from failure_classification import ImplementationFailure, LocatorOrSyncError, ShellContractBrokenError
from pages import Pages, key, text

_SN = os.environ.get("TARGET_DEVICE")


def _driver():
    return UiDriver.connect(device_sn=_SN) if _SN else UiDriver.connect()


class DeletedFolderLifecycleTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.driver = _driver()

    def tearDown(self):
        Pages(self.driver).force_stop()

    def _reset_seed(self):
        cleanup.reset_to_seed(self.driver, ensure_text=True, ensure_checklist=False)

    def _tap_key(self, key_name):
        if key_name == "note_card_alpha":
            try:
                Pages(self.driver).tap_key(key_name)
            except AssertionError:
                Pages(self.driver).tap_label(self.current_seeded_title)
        else:
            Pages(self.driver).tap_key(key_name)

    def _assert_text(self, value, timeout=3):
        try:
            Pages(self.driver).wait_for_selector(text(value), timeout=timeout)
        except LocatorOrSyncError as exc:
            raise ImplementationFailure(
                "expected business result text did not appear: %s" % value
            ) from exc

    def _assert_notes_list(self):
        self._assert_text(L.APP_NAME)

    def _assert_no_text(self, value):
        self.assertFalse(Pages(self.driver).exists_selector(text(value)), "unexpected visible text: %s" % value)

    def _assert_search_scope_absent(self, scope_key, title):
        """Prove exact collection absence with the public scoped search surface."""
        pages = Pages(self.driver)
        pages.open_notes()
        pages.open_search()
        pages.input_key("search_input", title, clear=True)
        self.assertEqual(pages.text_for_key("search_input"), title)
        pages.tap_key(scope_key)
        pages.wait_for_selector(key(scope_key), timeout=3)
        self._assert_no_text(title)

    def _seeded_text_title(self):
        for value in (L.SAMPLE_TEXT_TITLE, "Hypium Notally Title"):
            if Pages(self.driver).exists_selector(text(value)):
                return value
        return L.SAMPLE_TEXT_TITLE

    def _seeded_text_body(self):
        for value in (L.SAMPLE_TEXT_BODY, "Hypium Notally body alpha"):
            if Pages(self.driver).exists_selector(text(value)):
                return value
        return L.SAMPLE_TEXT_BODY

    def _long_key(self, key_name):
        if key_name == "note_card_alpha":
            try:
                Pages(self.driver).long_press_key(key_name)
            except AssertionError:
                Pages(self.driver).long_press_label(self.current_seeded_title)
        else:
            Pages(self.driver).long_press_key(key_name)

    def _select_seeded_text_note(self):
        self._reset_seed()
        self.current_seeded_title = self._seeded_text_title()
        self.current_seeded_body = self._seeded_text_body()
        try:
            Pages(self.driver).wait_for_selector(key("note_card_alpha"), timeout=3)
        except AssertionError:
            Pages(self.driver).wait_for_selector(text(self.current_seeded_title), timeout=3)
        self._long_key("note_card_alpha")
        Pages(self.driver).wait_for_selector(key("action_more"), timeout=3)

    def _open_deleted_fixture_note(self):
        cleanup.reset_to_seed(self.driver, ensure_text=True, ensure_checklist=False)
        Pages(self.driver).open_deleted()
        try:
            self._assert_text(L.DELETED_SAMPLE_TITLE)
            self._assert_text(L.DELETED_SAMPLE_BODY)
        except AssertionError as exc:
            raise ShellContractBrokenError(
                "public deleted fixture missing: %s" % L.DELETED_SAMPLE_TITLE
            ) from exc

    def _action_menu_action(self, action_key):
        self._tap_key("action_more")
        Pages(self.driver).wait_for_selector(key("action_overflow_menu"), timeout=3)
        self._tap_key(action_key)

    def test_delete_then_delete_all_clears_deleted_folder(self):
        self._select_seeded_text_note()
        title = self.current_seeded_title
        self._action_menu_action("action_menu_delete")

        self._assert_text("Deleted")
        self._assert_text(title)
        self._tap_key("toolbar_delete_all")
        self._assert_no_text(title)

    def test_deleted_lifecycle_01_delete_moves_note_out_of_notes(self):
        self._select_seeded_text_note()
        title = self.current_seeded_title
        body = self.current_seeded_body
        self._action_menu_action("action_menu_delete")
        self._assert_text("Deleted")
        self._assert_text(title)
        self._assert_text(body)
        Pages(self.driver).open_notes()
        self._assert_notes_list()
        self._assert_no_text(title)
        self._assert_text(L.SAMPLE_LIST_TITLE)
        self._assert_search_scope_absent("search_scope_notes", title)

        Pages(self.driver).relaunch_existing()
        Pages(self.driver).open_deleted()
        self._assert_text(title)
        self._assert_text(body)
        Pages(self.driver).open_notes()
        self._assert_no_text(title)
        self._assert_text(L.SAMPLE_LIST_TITLE)
        self._assert_search_scope_absent("search_scope_notes", title)

    def test_deleted_lifecycle_02_deleted_folder_renders_moved_note(self):
        self._select_seeded_text_note()
        title = self.current_seeded_title
        self._action_menu_action("action_menu_delete")
        self._assert_text("Deleted")
        self._assert_text(title)

    def test_deleted_lifecycle_03_delete_all_removes_deleted_notes(self):
        self._open_deleted_fixture_note()
        title = L.DELETED_SAMPLE_TITLE
        self._assert_text("Deleted")
        self._assert_text(title)
        self._tap_key("toolbar_delete_all")
        self._assert_no_text(title)
        Pages(self.driver).relaunch_existing()
        Pages(self.driver).open_deleted()
        self._assert_no_text(title)
        self._assert_search_scope_absent("search_scope_deleted", title)
        self._assert_search_scope_absent("search_scope_notes", title)
        Pages(self.driver).open_notes()
        self._assert_no_text(title)
        self._assert_text(L.SAMPLE_LIST_TITLE)

    def test_make_copy_keeps_original_and_adds_copy(self):
        self._select_seeded_text_note()
        title = self.current_seeded_title
        self._action_menu_action("action_menu_make_copy")

        self._assert_notes_list()
        self._assert_text(title)
        self._assert_text(title + " Copy")

    def test_make_copy_01_selection_enters_action_mode(self):
        self._select_seeded_text_note()
        Pages(self.driver).wait_for_selector(key("action_more"), timeout=3)

    def test_make_copy_02_copy_keeps_original_note(self):
        self._select_seeded_text_note()
        title = self.current_seeded_title
        self._action_menu_action("action_menu_make_copy")
        self._assert_text(title)

    def test_make_copy_03_copy_adds_distinct_row(self):
        self._select_seeded_text_note()
        title = self.current_seeded_title
        self._action_menu_action("action_menu_make_copy")
        self._assert_text(title)
        self._assert_text(title + " Copy")

    def test_make_copy_04_exits_action_mode_to_usable_notes(self):
        self._select_seeded_text_note()
        title = self.current_seeded_title
        self._action_menu_action("action_menu_make_copy")
        self._assert_notes_list()
        self._assert_text(title)
        self.assertFalse(Pages(self.driver).exists_selector(key("action_pin")), "selection toolbar remained visible after copy")

    def test_make_copy_05_copy_preserves_note_content_when_opened(self):
        self._select_seeded_text_note()
        title = self.current_seeded_title
        body = self.current_seeded_body
        self._action_menu_action("action_menu_make_copy")
        self.driver.touch(text(title + " Copy"))
        Pages(self.driver).wait(0.5)
        self._assert_text(title + " Copy")
        self._assert_text(body)

    def test_make_copy_06_copy_persists_after_relaunch_without_reseed(self):
        self._select_seeded_text_note()
        title = self.current_seeded_title
        self._action_menu_action("action_menu_make_copy")
        self._assert_text(title + " Copy")
        Pages(self.driver).launch_clean(params={})
        self._assert_notes_list()
        self._assert_text(title)
        self._assert_text(title + " Copy")


if __name__ == "__main__":
    unittest.main()
