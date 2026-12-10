# Focused Round14 row overflow regression tests.
import time
import unittest

from hypium import BY

from failure_classification import LocatorOrSyncError, ShellContractBrokenError
from helpers import (
    any_contains_visible,
    any_exact_visible,
    any_visible,
    collect_scrolled_texts,
    current_texts,
    dump_layout_json,
    get_driver,
    hdc_shell,
    long_click_label_candidates,
    parse_bounds_rect,
    reopen_surface_from_default,
    required_replace_text,
    reset_app_data,
    start_app_state,
    touch_label_candidates,
)


def _walk(node):
    yield node
    for child in node.get("children") or []:
        yield from _walk(child)


def _node_values(node):
    attrs = node.get("attributes") or {}
    return [
        str(attrs.get(key) or "").strip()
        for key in (
            "text",
            "originalText",
            "description",
            "accessibilityText",
            "accessibilityDescription",
            "hint",
        )
    ]


def _vertical_overlap(a, b):
    return max(0, min(a[3], b[3]) - max(a[1], b[1]))


def tap_folder_row_overflow(folder_name="Alarms"):
    data = dump_layout_json()
    nodes = list(_walk(data))
    folder_rect = None
    for node in nodes:
        if folder_name in _node_values(node):
            rect = parse_bounds_rect(str((node.get("attributes") or {}).get("bounds") or ""))
            if rect:
                folder_rect = rect
                break
    if not folder_rect:
        raise ShellContractBrokenError(f"required public folder row is missing: {folder_name}")

    candidates = []
    exact_action = f"{folder_name} overflow actions"
    for node in nodes:
        values = _node_values(node)
        rect = parse_bounds_rect(str((node.get("attributes") or {}).get("bounds") or ""))
        if not rect:
            continue
        if exact_action in values:
            candidates.append((2, 0, rect[0], rect))
            continue
        if "Properties" not in values:
            continue
        overlap = _vertical_overlap(folder_rect, rect)
        if overlap <= 0 or rect[0] <= folder_rect[2]:
            continue
        candidates.append((1, overlap, rect[0], rect))
    if not candidates:
        raise ShellContractBrokenError(
            f"required public overflow action is missing for row {folder_name}"
        )
    candidates.sort(key=lambda item: (item[0], item[1], item[2]), reverse=True)
    best_rank = candidates[0][:3]
    best_rects = {item[3] for item in candidates if item[:3] == best_rank}
    if len(best_rects) != 1:
        raise LocatorOrSyncError(
            f"ambiguous overflow action for row {folder_name}: {sorted(best_rects)}"
        )
    rect = next(iter(best_rects))
    x = (rect[0] + rect[2]) // 2
    y = (rect[1] + rect[3]) // 2
    hdc_shell(f"uitest uiInput click {x} {y}", timeout=10)
    time.sleep(1.0)


def assert_all_visible(testcase, texts, labels, context):
    missing = [label for label in labels if not any_visible(texts, [label])]
    testcase.assertFalse(missing, f"{context} missing labels {missing}: {texts}")


class Round14RowOverflowRegression(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.driver = get_driver()

    def setUp(self):
        reset_app_data()

    def _assert_alarms_moved_to_documents(self):
        after = current_texts()
        self.assertTrue(any_exact_visible(after, ["/storage/emulated/0/Documents"]),
                        f"paste did not remain in the Documents destination: {after}")
        self.assertTrue(any_exact_visible(after, ["Alarms"]),
                        f"moved Alarms row missing from Documents: {after}")
        reopen_surface_from_default(
            "home",
            anchors=[["Home"], ["/storage/emulated/0"], ["Documents"]],
        )
        root = current_texts()
        self.assertFalse(any_exact_visible(root, ["Alarms"]),
                         f"cut source remained in the root list after relaunch: {root}")
        touch_label_candidates(self.driver, ["Documents"])
        reopened = current_texts()
        self.assertTrue(any_exact_visible(reopened, ["/storage/emulated/0/Documents"]),
                        f"Documents destination did not reopen: {reopened}")
        self.assertTrue(any_exact_visible(reopened, ["Alarms"]),
                        f"cut/paste result did not persist in Documents: {reopened}")

    def test_row_overflow_menu_shows_expected_actions(self):
        start_app_state("home")
        before = current_texts()
        self.assertTrue(any_visible(before, ["/storage/emulated/0"]), f"root path not visible before tap: {before}")
        self.assertTrue(any_visible(before, ["Alarms"]), f"Alarms row not visible before tap: {before}")
        tap_folder_row_overflow("Alarms")
        after = current_texts()
        expected_menu = ["Cut", "Copy", "Delete", "Rename", "Properties", "Compress", "Add to Bookmarks"]
        missing = [label for label in expected_menu if not any_visible(after, [label])]
        self.assertFalse(missing, f"row overflow menu missing {missing}; after={after}")

    def test_row_overflow_keeps_root_list_visible(self):
        start_app_state("home")
        tap_folder_row_overflow("Alarms")
        after = current_texts()
        self.assertTrue(any_visible(after, ["/storage/emulated/0"]), f"root path disappeared after overflow tap: {after}")
        self.assertTrue(any_visible(after, ["Alarms"]), f"underlying root row disappeared after overflow tap: {after}")
        self.assertTrue(any_visible(after, ["Android"]), f"root list was not kept underneath menu: {after}")

    def test_row_overflow_does_not_open_folder_destination(self):
        start_app_state("home")
        tap_folder_row_overflow("Alarms")
        after = current_texts()
        self.assertFalse(any_exact_visible(after, ["/storage/emulated/0/Alarms"]), f"overflow tap navigated into Alarms folder: {after}")
        self.assertFalse(any_exact_visible(after, ["Subfolder", "Nested", "readme.txt"]), f"folder destination content became visible after overflow tap: {after}")
        self.assertFalse(any_visible(after, ["Recordings"]), f"ContextBackList-only content replaced the main list: {after}")

    def test_row_properties_reports_selected_alarms_path(self):
        start_app_state("home")
        tap_folder_row_overflow("Alarms")
        touch_label_candidates(self.driver, ["Properties"])
        after = current_texts()
        self.assertTrue(any_visible(after, ["Properties"]), f"properties surface did not open: {after}")
        self.assertTrue(any_exact_visible(after, ["Alarms"]), f"properties did not identify selected row name: {after}")
        self.assertTrue(any_contains_visible(after, ["/storage/emulated/0/Alarms"]),
                        f"properties did not report selected row path: {after}")

    def test_delete_confirmation_removes_selected_alarms_row(self):
        start_app_state("home")
        before = current_texts()
        self.assertTrue(any_visible(before, ["/storage/emulated/0"]), f"root path not visible before delete: {before}")
        self.assertTrue(any_exact_visible(before, ["Alarms"]), f"Alarms row not visible before delete: {before}")
        tap_folder_row_overflow("Alarms")
        touch_label_candidates(self.driver, ["Delete"])
        confirm = current_texts()
        assert_all_visible(self, confirm, ["Delete selected item?", "DELETE"],
                           "delete confirmation for row action")
        self.assertTrue(any_exact_visible(confirm, ["Alarms"]) or any_visible(confirm, ["/storage/emulated/0/Alarms"]),
                        f"delete confirmation was not bound to the Alarms row: {confirm}")
        touch_label_candidates(self.driver, ["DELETE"])
        after = current_texts()
        self.assertTrue(any_visible(after, ["/storage/emulated/0"]), f"root list not active after delete: {after}")
        self.assertFalse(any_exact_visible(after, ["Alarms"]),
                         f"deleted Alarms row remained visible in root list: {after}")
        self.assertTrue(any_exact_visible(after, ["Documents"]),
                        f"delete corrupted unrelated Documents row: {after}")
        self.assertTrue(any_exact_visible(after, ["sample.zip"]),
                        f"delete corrupted unrelated archive row: {after}")
        reopen_surface_from_default(
            "home",
            anchors=[["Home"], ["/storage/emulated/0"], ["Documents"], ["sample.zip"]],
        )
        relaunched = current_texts()
        self.assertFalse(any_exact_visible(relaunched, ["Alarms"]),
                         f"deleted Alarms row returned after relaunch: {relaunched}")
        self.assertTrue(any_exact_visible(relaunched, ["Documents", "sample.zip"]),
                        f"unrelated root rows were not preserved after relaunch: {relaunched}")

    def test_copy_stages_paste_without_changing_root_list(self):
        start_app_state("home")
        before = current_texts()
        self.assertTrue(any_exact_visible(before, ["Documents"]),
                        f"SHELL_CONTRACT_BROKEN: public Documents destination missing: {before}")
        long_click_label_candidates(["Alarms"], required=True)
        selected = current_texts()
        self.assertTrue(any_contains_visible(selected, ["1 selected"]),
                        f"copy source did not enter one-item selection: {selected}")
        touch_label_candidates(self.driver, ["Copy"])
        staged = current_texts()
        assert_all_visible(self, staged, ["PASTE", "CANCEL"], "copy paste staging controls")
        touch_label_candidates(self.driver, ["CANCEL"])
        after = collect_scrolled_texts()
        assert_all_visible(self, after, ["/storage/emulated/0", "Alarms", "Documents", "sample.zip"],
                           "root list after cancelling staged copy")
        self.assertFalse(any_visible(after, ["PASTE", "CANCEL"]),
                         f"copy cancel left paste staging active: {after}")

    def test_cut_then_paste_returns_to_root_with_operation_status(self):
        start_app_state("home")
        before = current_texts()
        self.assertTrue(any_exact_visible(before, ["Documents"]),
                        f"SHELL_CONTRACT_BROKEN: public Documents destination missing: {before}")
        long_click_label_candidates(["Alarms"], required=True)
        touch_label_candidates(self.driver, ["Cut"])
        staged = current_texts()
        assert_all_visible(self, staged, ["PASTE", "CANCEL"], "cut paste staging controls")
        touch_label_candidates(self.driver, ["Documents"])
        touch_label_candidates(self.driver, ["PASTE"])
        self.assertFalse(any_visible(current_texts(), ["PASTE", "CANCEL"]),
                         "paste staging did not finish")
        self._assert_alarms_moved_to_documents()

    def test_rename_dialog_prefills_selected_row_and_confirm_returns_folder(self):
        start_app_state("home")
        tap_folder_row_overflow("Alarms")
        touch_label_candidates(self.driver, ["Rename"])
        dialog = current_texts()
        assert_all_visible(self, dialog, ["Rename", "Alarms", "CANCEL"],
                           "prefilled rename dialog for selected row")
        self.assertTrue(any_exact_visible(dialog, ["RENAME", "CREATE"]),
                        f"rename dialog missing a confirmation action: {dialog}")
        input_box = self.driver.find_component(BY.type("TextInput"))
        required_replace_text(self.driver, input_box, "Alarms-Renamed", "rename TextInput")
        live_dialog = current_texts()
        self.assertTrue(any_exact_visible(live_dialog, ["Alarms-Renamed"]),
                        f"rename input did not expose the live replacement value: {live_dialog}")
        touch_label_candidates(self.driver, ["RENAME", "CREATE"])
        after = current_texts()
        self.assertTrue(any_visible(after, ["/storage/emulated/0"]),
                        f"rename confirmation did not return to the root folder context: {after}")
        self.assertTrue(any_exact_visible(after, ["Alarms-Renamed"]), f"renamed row missing after confirmation: {after}")
        self.assertFalse(any_exact_visible(after, ["Alarms"]), f"old row name remained after rename: {after}")

    def test_folder_row_overflow_opens_menu_without_navigation(self):
        start_app_state("home")
        before = current_texts()
        self.assertTrue(any_visible(before, ["/storage/emulated/0"]), f"root path not visible before tap: {before}")
        self.assertTrue(any_visible(before, ["Alarms"]), f"Alarms row not visible before tap: {before}")

        tap_folder_row_overflow("Alarms")
        after = current_texts()

        expected_menu = ["Cut", "Copy", "Delete", "Rename", "Properties", "Compress", "Add to Bookmarks"]
        missing = [label for label in expected_menu if not any_visible(after, [label])]
        self.assertFalse(missing, f"row overflow menu missing {missing}; after={after}")
        self.assertTrue(any_visible(after, ["/storage/emulated/0"]), f"root path disappeared after overflow tap: {after}")
        self.assertTrue(any_visible(after, ["Alarms"]), f"underlying root row disappeared after overflow tap: {after}")
        self.assertTrue(any_visible(after, ["Android"]), f"root list was not kept underneath menu: {after}")
        self.assertFalse(any_exact_visible(after, ["/storage/emulated/0/Alarms"]),
                         f"overflow tap navigated into Alarms folder: {after}")
        self.assertFalse(any_contains_visible(after, ["Alarms updated"]),
                         f"overflow tap should not record a row-open action status: {after}")
        self.assertFalse(any_exact_visible(after, ["Subfolder", "Nested", "readme.txt"]),
                         f"folder destination content became visible after overflow tap: {after}")
        self.assertFalse(any_visible(after, ["Recordings"]),
                         f"ContextBackList-only content replaced the main list: {after}")

    def test_row_overflow_cut_paste_reports_selected_row_operation(self):
        start_app_state("home")
        before = current_texts()
        self.assertTrue(any_exact_visible(before, ["Documents"]),
                        f"SHELL_CONTRACT_BROKEN: public Documents destination missing: {before}")
        tap_folder_row_overflow("Alarms")
        touch_label_candidates(self.driver, ["Cut"])
        staged = current_texts()
        assert_all_visible(self, staged, ["PASTE", "CANCEL"], "row cut paste staging controls")
        touch_label_candidates(self.driver, ["Documents"])
        touch_label_candidates(self.driver, ["PASTE"])
        self.assertFalse(any_visible(current_texts(), ["PASTE", "CANCEL"]),
                         "row paste left staging controls active")
        self._assert_alarms_moved_to_documents()


if __name__ == "__main__":
    unittest.main()
