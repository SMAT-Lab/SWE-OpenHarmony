import re
import unittest
import time

from helpers import (
    any_contains_visible,
    any_exact_visible,
    any_visible,
    current_texts,
    dump_layout_json,
    editable_node_present,
    hdc_shell,
    input_text_near_label,
    semantic_dialog_visible,
    long_click_label_candidates,
    reopen_surface_from_default,
    reset_app_data,
    reset_scroll_to_top,
    row_visible_values_for_label,
    start_app_state,
    touch_label_candidates,
    touch_smallest_clickable_subtree,
)


class AmazeFocusedBehavior(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # These tests use hdc/uitest layout dumps directly. Avoid creating a
        # Hypium UiDriver session here; driver startup dominates the 60s
        # per-spec timeout and is unnecessary for these point-level checks.
        cls.driver = None

    def setUp(self):
        # Every scored method starts from the same public fresh-install state.
        # This keeps correct persisted preferences and file mutations in an
        # earlier method from reversing the action exercised by a later one.
        reset_app_data()

    def _texts(self):
        texts = current_texts()
        self.assertTrue(texts, "screen dump has no visible text")
        return texts

    def _tap(self, *labels):
        touch_label_candidates(self.driver, list(labels), required=True)

    def _assert_all_visible(self, texts, labels, context):
        missing = [label for label in labels if not any_visible(texts, [label])]
        self.assertFalse(missing, f"{context} missing labels {missing}: {texts}")

    def _open_fab_menu(self):
        start_app_state("home")
        self._tap("Add", "Open add menu")
        texts = self._texts()
        self._assert_all_visible(texts, ["Folder", "File"], "FAB menu from the home shell")

    def _open_alarms_fab_menu(self):
        start_app_state("home")
        self._tap("Alarms")
        folder_texts = self._texts()
        self.assertTrue(
            any_exact_visible(folder_texts, ["/storage/emulated/0/Alarms"]),
            f"public Alarms folder was not reached from home: {folder_texts}",
        )
        self._tap("Add", "Open add menu")
        texts = self._texts()
        self._assert_all_visible(texts, ["Folder", "File"], "FAB menu from the Alarms folder")

    def _open_navigation_drawer(self):
        start_app_state("home")
        self._tap("Open navigation drawer", "Navigate up")
        texts = self._texts()
        self.assertTrue(any_visible(texts, ["Quick access", "Recent files", "Images"]), f"navigation drawer did not open: {texts}")

    def _has_pending_save_marker(self, texts):
        """Recognize user-visible unsaved state without treating explicit clean state as dirty."""
        for value in texts:
            normalized = str(value).strip().lower()
            if any(clean in normalized for clean in ("no unsaved changes", "no pending changes", "saved, not modified")):
                continue
            if "unsaved" in normalized:
                return True
            if "modified" in normalized and "cleared" not in normalized and "saved state" not in normalized:
                return True
            if normalized in {"*", "modified", "edited"}:
                return True
        return False

    def _search_position_indicators(self, texts):
        """Return visible search indicators that identify a current result position."""
        indicators = set()
        for value in texts:
            normalized = str(value).strip().lower()
            has_position = re.search(r"\b\d+\s*(?:/|of)\s*\d+\b", normalized)
            if not has_position:
                continue
            if any(word in normalized for word in ("result", "results", "match", "matches", "highlight", "found")):
                indicators.add(normalized)
        return indicators

    def _control_boolean_state(self, label):
        states = []
        stack = [dump_layout_json()]
        while stack:
            node = stack.pop()
            if not isinstance(node, dict):
                continue
            stack.extend(node.get("children") or [])
            attrs = node.get("attributes") or {}
            searchable = " ".join(
                str(attrs.get(key) or "")
                for key in (
                    "text", "originalText", "description", "accessibilityText",
                    "accessibilityDescription", "key",
                )
            ).lower()
            if label.lower() not in searchable:
                continue
            for key in ("checked", "selected"):
                value = str(attrs.get(key) or "").lower()
                if value in {"true", "false"}:
                    states.append((key, value))
            accessibility_state = next(
                (
                    token for token in ("not selected", "selected", "not checked", "checked", "off", "on")
                    if re.search(rf"(?:^|\W){re.escape(token)}(?:\W|$)", searchable)
                ),
                None,
            )
            if accessibility_state:
                states.append(("accessibility", accessibility_state))
        return tuple(sorted(set(states)))

    def _assert_preference_row_state(self, texts, label, enabled):
        """Accept text or checked/selected state only within the matched row subtree."""
        actual = [str(value).strip() for value in texts if str(value).strip()]
        row_values = row_visible_values_for_label(dump_layout_json(), label)
        self.assertTrue(row_values, f"preference row {label!r} is missing: {actual}")
        expected = {"on", "enabled", "checked=true", "selected=true"} if enabled else {
            "off", "disabled", "checked=false", "selected=false",
        }
        normalized = " ".join(row_values).lower()
        self.assertTrue(
            any(re.search(rf"(?:^|\W){re.escape(token)}(?:\W|$)", normalized) for token in expected),
            f"preference row {label!r} did not expose "
            f"{'enabled' if enabled else 'disabled'} state on its own row: {row_values}",
        )

    def _editor_text_values(self):
        values = []
        stack = [dump_layout_json()]
        while stack:
            node = stack.pop()
            if not isinstance(node, dict):
                continue
            stack.extend(node.get("children") or [])
            attrs = node.get("attributes") or {}
            searchable = " ".join(
                str(attrs.get(key) or "")
                for key in (
                    "description", "accessibilityText", "accessibilityDescription",
                    "hint", "key", "id",
                )
            ).lower()
            if "main text edit field" not in searchable:
                continue
            for key in ("text", "originalText"):
                value = str(attrs.get(key) or "")
                if value and value not in values and value != "Main text edit field":
                    values.append(value)
        return values

    def _assert_editor_contains(self, token):
        values = self._editor_text_values()
        self.assertTrue(
            any(token in value for value in values),
            f"editor buffer does not contain {token!r}: {values}",
        )

    def _search_field_values(self):
        values = []
        stack = [dump_layout_json()]
        while stack:
            node = stack.pop()
            if not isinstance(node, dict):
                continue
            stack.extend(node.get("children") or [])
            attrs = node.get("attributes") or {}
            if str(attrs.get("type") or "").strip().lower() != "textinput":
                continue
            searchable = " ".join(
                str(attrs.get(key) or "")
                for key in (
                    "description", "accessibilityText", "accessibilityDescription",
                    "hint", "key", "id",
                )
            ).lower()
            if not any(anchor in searchable for anchor in ("search query field", "find query", "type to search")):
                continue
            for key in ("text", "originalText"):
                value = str(attrs.get(key) or "")
                if value and value not in values:
                    values.append(value)
        return values

    def _search_overlay_visible(self):
        return editable_node_present(
            dump_layout_json(),
            ["Search query field", "Find query", "Type to search"],
        )

    def _assert_search_contains(self, token):
        values = self._search_field_values()
        self.assertTrue(
            any(token in value for value in values),
            f"search input was not delivered to the live field: expected {token!r}, values={values}",
        )

    def _assert_clean_editor_exits_without_save_prompt(self):
        hdc_shell("uitest uiInput keyEvent Back", timeout=10)
        time.sleep(1.0)
        layout = dump_layout_json()
        texts = current_texts()
        self.assertFalse(
            semantic_dialog_visible(
                layout,
                "Unsaved Changes",
                ["Save changes before exiting", "NO", "YES"],
            ),
            f"clean editor opened an unsaved-changes dialog on Back: {texts}",
        )
        self.assertTrue(
            any_exact_visible(texts, ["/storage/emulated/0", "/storage/emulated/0/Alarms"]),
            f"Back did not acknowledge a file-list destination: {texts}",
        )
        self.assertFalse(
            any_exact_visible(texts, ["Text Editor"]),
            f"Back did not leave the clean editor: {texts}",
        )

    def _assert_archive_entries_selected(self, texts):
        count_visible = any(
            re.search(r"\b3\s+(?:items?\s+)?selected\b", str(value), re.IGNORECASE)
            for value in texts
        )
        checked_nodes = 0
        selected_entries = set()
        stack = [dump_layout_json()]
        while stack:
            node = stack.pop()
            if not isinstance(node, dict):
                continue
            stack.extend(node.get("children") or [])
            attrs = node.get("attributes") or {}
            checked = str(attrs.get("checked") or "").lower() == "true"
            selected = str(attrs.get("selected") or "").lower() == "true"
            values = " ".join(str(attrs.get(key) or "") for key in (
                "text", "originalText", "description", "accessibilityText",
                "accessibilityDescription",
            )).lower()
            state_named = "checked" in values or "selected" in values
            if checked or selected:
                checked_nodes += 1
            for entry in ("archive-folder", "resume.txt", "notes.txt"):
                if entry in values and (checked or selected or state_named):
                    selected_entries.add(entry)
        self.assertTrue(
            count_visible or checked_nodes >= 3 or len(selected_entries) == 3,
            f"archive rows did not expose a selected state after Select all: {texts}",
        )

    def test_archive_select_all_records_selection(self):
        start_app_state("archive")
        self._tap("Select all")
        texts = self._texts()
        self._assert_archive_entries_selected(texts)

    def test_archive_toolbar_and_entries_visible(self):
        start_app_state("home")
        self._tap("sample.zip")
        texts = self._texts()
        self.assertTrue(any_visible(texts, ["sample.zip"]), f"archive title missing: {texts}")
        self.assertTrue(any_visible(texts, ["Exit archive"]), f"archive exit action missing: {texts}")
        self.assertTrue(any_visible(texts, ["archive-folder", "resume.txt", "notes.txt"]), f"archive entry list missing: {texts}")

    def test_archive_select_all_keeps_archive_page(self):
        start_app_state("archive")
        self._tap("Select all")
        texts = self._texts()
        self._assert_archive_entries_selected(texts)
        self._assert_all_visible(texts, ["sample.zip", "Exit archive"], "archive chrome disappeared after select-all")
        self._assert_all_visible(texts, ["archive-folder", "resume.txt", "notes.txt"], "archive entries disappeared after select-all")

    def test_archive_extract_selected_opens_confirm_for_archive_entries(self):
        start_app_state("archive")
        self._tap("Select all")
        self._assert_archive_entries_selected(self._texts())
        self._tap("Extract selected")
        texts = self._texts()
        self._assert_all_visible(texts, ["Extract archive", "EXTRACT", "CANCEL"], "extract confirmation")
        self.assertTrue(
            any_contains_visible(texts, ["3 selected"]) or all(
                any_visible(texts, [entry]) for entry in ("archive-folder", "resume.txt", "notes.txt")
            ),
            f"extract confirmation is not tied to the selected archive entries: {texts}",
        )

    def test_archive_extract_confirm_returns_to_root_without_entry_leak(self):
        start_app_state("archive")
        self._tap("Whole-archive extract")
        confirm = self._texts()
        self._assert_all_visible(confirm, ["Extract archive", "EXTRACT"], "whole-archive extract confirmation")
        self._tap("EXTRACT")
        texts = self._texts()
        self._assert_all_visible(texts, ["/storage/emulated/0", "Alarms", "Documents", "sample.zip"], "root list after extract confirm")
        self.assertFalse(any_exact_visible(texts, ["archive-folder"]), f"archive entries leaked onto root list after extract: {texts}")

    def test_about_licenses_opens_component_list(self):
        start_app_state("about")
        self._tap("Licenses")
        texts = self._texts()
        self.assertTrue(any_visible(texts, ["Amaze File Manager includes third-party open-source components"]), f"license list intro missing: {texts}")
        self.assertTrue(any_visible(texts, ["Apache License 2.0", "Commons IO", "junrar archive library"]), f"license component rows missing: {texts}")

    def test_fab_file_opens_new_file_dialog_with_default_name(self):
        self._open_fab_menu()
        self._tap("File")
        texts = self._texts()
        self._assert_all_visible(texts, ["New File", "new-file.txt", "CREATE"], "new-file dialog")
        self.assertFalse(any_exact_visible(texts, ["/storage/emulated/0/Alarms"]), f"new-file dialog should not complete before CREATE: {texts}")

    def test_fab_file_create_reaches_created_file_destination(self):
        self._open_alarms_fab_menu()
        self._tap("File")
        dialog_texts = self._texts()
        self._assert_all_visible(dialog_texts, ["New File", "new-file.txt", "CREATE"], "new-file dialog before CREATE")
        self._tap("CREATE")
        layout = dump_layout_json()
        texts = current_texts()
        self.assertFalse(
            semantic_dialog_visible(layout, "New File", ["CREATE", "CANCEL"]),
            f"new-file dialog remained open after CREATE: {texts}",
        )
        self.assertTrue(any_visible(texts, ["/storage/emulated/0/Alarms"]), f"new file did not return to destination folder: {texts}")
        self.assertTrue(any_visible(texts, ["new-file.txt"]), f"created file row missing after CREATE: {texts}")
        self.assertTrue(
            any_contains_visible(texts, ["create completed", "file created", "created successfully", "creation complete"]),
            f"CREATE did not report a completed create operation: {texts}",
        )

    def test_fab_file_cancel_keeps_folder_unchanged(self):
        self._open_alarms_fab_menu()
        self._tap("File")
        dialog_texts = self._texts()
        self._assert_all_visible(dialog_texts, ["New File", "new-file.txt", "CANCEL"], "new-file dialog before CANCEL")
        self._tap("CANCEL")
        layout = dump_layout_json()
        texts = current_texts()
        self.assertFalse(
            semantic_dialog_visible(layout, "New File", ["CREATE", "CANCEL"]),
            f"new-file dialog remained open after cancel: {texts}",
        )
        self.assertFalse(
            any_contains_visible(texts, ["file created", "created successfully", "creation complete"]),
            f"cancel falsely reported file creation completion: {texts}",
        )
        self.assertTrue(any_exact_visible(texts, ["/storage/emulated/0/Alarms"]), f"Alarms folder missing after cancel: {texts}")
        self.assertTrue(any_visible(texts, ["readme.txt"]), f"existing folder row missing after cancel: {texts}")
        self.assertFalse(any_exact_visible(texts, ["new-file.txt"]), f"cancel unexpectedly inserted default file row: {texts}")

    def test_fab_folder_requires_name_before_create(self):
        self._open_fab_menu()
        self._tap("Folder")
        texts = self._texts()
        self._assert_all_visible(texts, ["New Folder", "Enter Name", "CREATE"], "new-folder dialog controls")
        self.assertFalse(any_contains_visible(texts, ["Folder created", "New Folder updated"]), f"empty folder name produced a success state: {texts}")

    def test_main_folder_row_opens_folder_path(self):
        start_app_state("home")
        self._tap("Alarms")
        texts = self._texts()
        self.assertTrue(
            any_exact_visible(texts, ["/storage/emulated/0/Alarms"]),
            f"folder path did not update exactly to the selected folder: {texts}",
        )
        self.assertTrue(any_visible(texts, ["Subfolder", "Nested", "readme.txt"]), f"folder contents missing: {texts}")

    def test_drawer_quick_access_opens_smart_folder(self):
        self._open_navigation_drawer()
        self._tap("Quick access")
        texts = self._texts()
        self.assertTrue(
            any_exact_visible(texts, ["/storage/emulated/0/Quick access"]),
            f"quick access drawer row did not navigate to its smart folder: {texts}",
        )
        self.assertTrue(any_visible(texts, ["Quick access smart pseudo-path 5", "resume.pdf"]), f"quick access list missing: {texts}")

    def test_drawer_recent_files_opens_recent_list(self):
        self._open_navigation_drawer()
        self._tap("Recent files")
        texts = self._texts()
        self.assertTrue(
            any_exact_visible(texts, ["/storage/emulated/0/Recent files"]),
            f"recent files drawer row did not navigate to its smart folder: {texts}",
        )
        self.assertTrue(any_visible(texts, ["Recent files smart pseudo-path 6", "test.apk"]), f"recent file list missing: {texts}")

    def test_drawer_images_opens_image_list(self):
        self._open_navigation_drawer()
        self._tap("Images")
        texts = self._texts()
        self.assertTrue(
            any_exact_visible(texts, ["/storage/emulated/0/Images"]),
            f"images drawer row did not navigate to its smart folder: {texts}",
        )
        self.assertTrue(any_visible(texts, ["Images smart pseudo-path 0", "test.jpg"]), f"image list missing: {texts}")

    def test_zip_row_opens_archive_browser(self):
        start_app_state("home")
        self._tap("sample.zip")
        texts = self._texts()
        self.assertTrue(any_visible(texts, ["sample.zip", "Exit archive"]), f"archive toolbar missing: {texts}")
        self.assertTrue(any_visible(texts, ["archive-folder", "resume.txt", "notes.txt"]), f"archive entries missing: {texts}")
        self.assertFalse(any_exact_visible(texts, ["/storage/emulated/0/sample.zip"]), f"zip row was treated as a normal folder: {texts}")

    def test_text_file_row_opens_editor(self):
        start_app_state("folder")
        self._tap("readme.txt")
        texts = self._texts()
        self.assertTrue(any_visible(texts, ["Text Editor"]), f"text editor did not open: {texts}")
        self.assertTrue(any_visible(texts, ["Main text edit field", "Save"]), f"text editor controls missing: {texts}")

    def test_select_all_updates_selection_count_and_names(self):
        start_app_state("home")
        baseline = self._texts()
        root_names = [
            value for value in baseline
            if any_exact_visible([value], ["Alarms", "Documents", "sample.zip"])
        ]
        self.assertEqual(len(root_names), 3, f"public root identities missing before select-all: {baseline}")
        long_click_label_candidates(["Alarms"], required=True)
        touch_smallest_clickable_subtree(["Open selection criteria popup", "Item count dropdown"])
        self._tap("All")
        texts = self._texts()
        count = next(
            (int(match.group(1)) for value in texts
             if (match := re.search(r"\b(\d+)\s+selected\b", str(value), re.IGNORECASE))),
            None,
        )
        self.assertIsNotNone(count, f"selection count did not update after select-all: {texts}")
        self.assertGreaterEqual(count, len(root_names), f"select-all count did not include public root identities: {texts}")
        for name in root_names:
            self.assertTrue(any_exact_visible(texts, [name]), f"selected root identity disappeared: {name}; {texts}")

    def test_selection_long_press_enters_one_selected(self):
        start_app_state("home")
        long_click_label_candidates(["Alarms"], required=True)
        texts = self._texts()
        self.assertTrue(any_contains_visible(texts, ["1 selected"]), f"long press did not enter one-item selection: {texts}")
        self.assertTrue(any_visible(texts, ["item count dropdown", "Open selection criteria popup"]), f"selection criteria control missing: {texts}")
        self.assertTrue(any_visible(texts, ["Alarms"]), f"selected root row disappeared after long press: {texts}")

    def test_selection_criteria_folders_filters_to_folder_count(self):
        start_app_state("home")
        long_click_label_candidates(["Alarms"], required=True)
        touch_smallest_clickable_subtree(["Open selection criteria popup", "Item count dropdown"])
        self._tap("All")
        all_texts = self._texts()
        all_count = next(
            (int(match.group(1)) for value in all_texts
             if (match := re.search(r"\b(\d+)\s+selected\b", str(value), re.IGNORECASE))),
            None,
        )
        self.assertIsNotNone(all_count, f"all-items selection count missing: {all_texts}")
        touch_smallest_clickable_subtree(["Open selection criteria popup", "Item count dropdown"])
        self._tap("Folders")
        texts = self._texts()
        folder_count = next(
            (int(match.group(1)) for value in texts
             if (match := re.search(r"\b(\d+)\s+selected\b", str(value), re.IGNORECASE))),
            None,
        )
        self.assertIsNotNone(folder_count, f"folder selection count missing: {texts}")
        self.assertGreater(folder_count, 0, f"folder criteria selected no rows: {texts}")
        self.assertLess(folder_count, all_count, f"folder criteria did not exclude visible files: all={all_count}, folders={folder_count}")

    def test_settings_switch_toggles_checked_state(self):
        start_app_state("settings_appearance")
        self._tap("Follow battery saver")
        self._assert_preference_row_state(self._texts(), "Follow battery saver", True)
        reopen_surface_from_default("settings_appearance")
        self._assert_preference_row_state(self._texts(), "Follow battery saver", True)

    def test_settings_circular_icons_toggle_persists_row_state(self):
        start_app_state("settings_appearance")
        self._tap("Use circular icons")
        self._assert_preference_row_state(self._texts(), "Use circular icons", False)
        reopen_surface_from_default("settings_appearance")
        self._assert_preference_row_state(self._texts(), "Use circular icons", False)

    def test_settings_colorize_icons_toggle_persists_row_state(self):
        start_app_state("settings_appearance")
        self._tap("Colorize icons")
        self._assert_preference_row_state(self._texts(), "Colorize icons", True)
        reopen_surface_from_default("settings_appearance")
        self._assert_preference_row_state(self._texts(), "Colorize icons", True)

    def test_settings_preference_updates_stay_on_appearance_page(self):
        start_app_state("settings_appearance")
        self._tap("Follow battery saver")
        self._tap("Use circular icons")
        texts = self._texts()
        self._assert_preference_row_state(texts, "Follow battery saver", True)
        self._assert_preference_row_state(texts, "Use circular icons", False)
        self._tap("Colorize icons")
        self._assert_preference_row_state(self._texts(), "Colorize icons", True)
        reopen_surface_from_default("settings_appearance")
        reopened = self._texts()
        self._assert_preference_row_state(reopened, "Follow battery saver", True)
        self._assert_preference_row_state(reopened, "Use circular icons", False)
        hdc_shell("uitest uiInput swipe 360 980 360 360 900", timeout=10)
        time.sleep(0.5)
        self._assert_preference_row_state(self._texts(), "Colorize icons", True)

    def test_interface_show_hidden_files_toggle_persists_state(self):
        start_app_state("settings_interface")
        self._tap("Show Hidden Files and Folders")
        self._assert_preference_row_state(self._texts(), "Show Hidden Files and Folders", True)
        reopen_surface_from_default("settings_interface")
        self._assert_preference_row_state(self._texts(), "Show Hidden Files and Folders", True)

    def test_interface_show_thumbnails_toggle_persists_state(self):
        start_app_state("settings_interface")
        self._tap("Show Thumbnails")
        self._assert_preference_row_state(self._texts(), "Show Thumbnails", False)
        reopen_surface_from_default("settings_interface")
        self._assert_preference_row_state(self._texts(), "Show Thumbnails", False)

    def test_interface_show_sizes_toggle_persists_state(self):
        start_app_state("settings_interface")
        self._tap("Show Sizes")
        self._assert_preference_row_state(self._texts(), "Show Sizes", False)
        reopen_surface_from_default("settings_interface")
        self._assert_preference_row_state(self._texts(), "Show Sizes", False)

    def test_interface_preference_updates_stay_scoped(self):
        start_app_state("settings_interface")
        self._tap("Show Hidden Files and Folders")
        self._tap("Show Thumbnails")
        texts = self._texts()
        self._assert_preference_row_state(texts, "Show Hidden Files and Folders", True)
        self._assert_preference_row_state(texts, "Show Thumbnails", False)
        self.assertTrue(any_exact_visible(texts, ["Show Sizes"]), f"sizes row disappeared after other preference changes: {texts}")
        reopen_surface_from_default("settings_interface")
        reopened = self._texts()
        self._assert_preference_row_state(reopened, "Show Hidden Files and Folders", True)
        self._assert_preference_row_state(reopened, "Show Thumbnails", False)

    def test_bookmark_add_edit_delete_updates_saved_rows(self):
        start_app_state("settings_bookmarks")
        self._tap("Add bookmark")
        texts = self._texts()
        joined = " ".join(texts).lower()
        self.assertTrue("downloads" in joined and "bookmark" in joined, f"Downloads bookmark row missing after add: {texts}")
        self._tap("Edit bookmark")
        texts = self._texts()
        joined = " ".join(texts).lower()
        self.assertTrue("documents" in joined and "edit" in joined, f"Documents bookmark edit state missing: {texts}")
        self._tap("Delete bookmark")
        texts = self._texts()
        self.assertFalse(any_exact_visible(texts, ["Documents", "Bookmark: Documents", "Bookmark Documents"]), f"Documents bookmark row remains after delete: {texts}")

    def test_bookmark_add_records_downloads_result(self):
        start_app_state("settings_bookmarks")
        before = self._texts()
        self.assertFalse(any_exact_visible(before, ["Downloads", "Bookmark: Downloads", "Bookmark Downloads"]),
                         f"Downloads bookmark was pre-seeded before Add bookmark: {before}")
        self._tap("Add bookmark")
        texts = self._texts()
        self.assertTrue(any_exact_visible(texts, ["Downloads", "Bookmark: Downloads", "Bookmark Downloads"]),
                        f"Downloads bookmark row missing after add: {texts}")
        self._assert_all_visible(texts, ["Add bookmark", "Edit bookmark", "Delete bookmark"],
                                 "bookmark controls after add")
        self.assertTrue(any_exact_visible(texts, ["Documents", "Bookmark: Documents", "Bookmark Documents"]), f"existing bookmark row disappeared after add: {texts}")
        reopen_surface_from_default("settings_bookmarks")
        reopened = self._texts()
        self.assertTrue(any_exact_visible(reopened, ["Downloads", "Bookmark: Downloads", "Bookmark Downloads"]),
                        f"Downloads bookmark did not persist after reopening Bookmarks: {reopened}")

    def test_bookmark_edit_records_documents_result(self):
        start_app_state("settings_bookmarks")
        self._tap("Edit bookmark")
        texts = self._texts()
        self.assertTrue(any_exact_visible(texts, ["Documents (edited)"]),
                        f"edited Documents bookmark row missing: {texts}")
        self.assertTrue(any_visible(texts, ["/storage/emulated/0/Documents"]),
                        f"edited Documents bookmark did not preserve its path: {texts}")
        self.assertFalse(any_exact_visible(texts, ["Documents"]),
                         f"old Documents bookmark label remained after edit: {texts}")
        self._assert_all_visible(texts, ["Add bookmark", "Edit bookmark", "Delete bookmark"],
                                 "bookmark controls after edit")
        reopen_surface_from_default("settings_bookmarks")
        reopened = self._texts()
        self.assertTrue(any_exact_visible(reopened, ["Documents (edited)"]),
                        f"edited bookmark label did not persist after reopening Bookmarks: {reopened}")
        self.assertTrue(any_visible(reopened, ["/storage/emulated/0/Documents"]),
                        f"edited bookmark path did not persist after reopening Bookmarks: {reopened}")

    def test_bookmark_delete_records_documents_result(self):
        start_app_state("settings_bookmarks")
        self._tap("Delete bookmark")
        texts = self._texts()
        self.assertFalse(any_exact_visible(texts, ["Documents", "Bookmark: Documents", "Bookmark Documents"]), f"Documents bookmark row remains after delete: {texts}")
        self._assert_all_visible(texts, ["Add bookmark", "Edit bookmark", "Delete bookmark"],
                                 "bookmark controls after delete")
        self.assertTrue(any_exact_visible(texts, ["Bookmarks", "Sidebar bookmarks screen", "Add bookmark"]),
                        f"bookmark surface identity disappeared after delete: {texts}")
        self.assertFalse(any_visible(texts, ["Not implemented", "Placeholder"]), f"delete fell back to a placeholder page: {texts}")
        reopen_surface_from_default("settings_bookmarks")
        reopened = self._texts()
        self.assertFalse(any_exact_visible(reopened, ["Documents", "Bookmark: Documents", "Bookmark Documents"]),
                         f"deleted Documents bookmark returned after reopening Bookmarks: {reopened}")
        self._assert_all_visible(reopened, ["Add bookmark", "Edit bookmark", "Delete bookmark"],
                                 "bookmark controls after persisted delete")

    def test_bookmark_sequence_retains_data_mutations(self):
        start_app_state("settings_bookmarks")
        self._tap("Add bookmark")
        self._tap("Edit bookmark")
        self.assertTrue(any_exact_visible(self._texts(), ["Documents (edited)"]),
                        "bookmark sequence did not retain the edit mutation before delete")
        self._tap("Delete bookmark")
        texts = self._texts()
        joined = " ".join(texts).lower()
        self.assertTrue("downloads" in joined and "bookmark" in joined, f"Downloads bookmark was lost after follow-up actions: {texts}")
        self.assertFalse(any_exact_visible(texts, ["Documents", "Documents (edited)", "Bookmark: Documents", "Bookmark Documents"]), f"deleted Documents bookmark returned after follow-up actions: {texts}")

    def test_behavior_remember_paths_toggle_persists_state(self):
        start_app_state("settings_behavior")
        self._tap("Remember paths")
        self._assert_preference_row_state(self._texts(), "Remember paths", False)
        reopen_surface_from_default("settings_behavior")
        self._assert_preference_row_state(self._texts(), "Remember paths", False)

    def test_behavior_retention_days_cycles_value(self):
        start_app_state("settings_behavior")
        self._tap("Retention days")
        texts = self._texts()
        self.assertTrue(any_exact_visible(texts, ["Retention days"]), f"retention-days row missing after value change: {texts}")
        self.assertTrue(any_exact_visible(texts, ["60 days"]), f"retention-days summary did not update: {texts}")
        reopen_surface_from_default("settings_behavior")
        self.assertTrue(any_exact_visible(self._texts(), ["60 days"]), "retention-days value did not survive reopening")

    def test_behavior_clear_cache_records_default_reset(self):
        start_app_state("settings_behavior")
        before = self._texts()
        self.assertFalse(any_visible(before, ["Defaults cleared"]),
                         f"clear-cache outcome was visible before tapping Clear cache: {before}")
        self._tap("Clear cache")
        texts = self._texts()
        self.assertTrue(any_exact_visible(texts, ["Defaults cleared"]), f"clear-cache row summary did not update: {texts}")
        self._assert_all_visible(texts, ["Remember paths", "Clear cache"],
                                 "behavior settings page after Clear cache")
        reopen_surface_from_default("settings_behavior")
        self.assertTrue(any_exact_visible(self._texts(), ["Defaults cleared"]),
                        "clear-cache result did not survive reopening")

    def test_behavior_updates_remain_independent_through_followups(self):
        start_app_state("settings_behavior")
        self._tap("Remember paths")
        self._tap("Retention days")
        self._tap("Clear cache")
        followup_texts = self._texts()
        self.assertTrue(any_visible(followup_texts, ["60 days"]),
                        f"retention-days value was lost: {followup_texts}")
        self.assertTrue(any_visible(followup_texts, ["Defaults cleared"]),
                        f"clear-cache summary missing after follow-up actions: {followup_texts}")
        reset_scroll_to_top()
        top_texts = self._texts()
        self._assert_preference_row_state(top_texts, "Remember paths", False)
        reopen_surface_from_default("settings_behavior")
        reopened = self._texts()
        self._assert_preference_row_state(reopened, "Remember paths", False)
        self.assertTrue(any_exact_visible(reopened, ["60 days"]), f"retention-days value was lost after reopening: {reopened}")
        self.assertTrue(any_exact_visible(reopened, ["Defaults cleared"]), f"clear-cache result was lost after reopening: {reopened}")

    def test_behavior_archive_extract_folder_cycles_path_value(self):
        start_app_state("settings_behavior")
        self._tap("Archive Extract Folder")
        texts = self._texts()
        self.assertTrue(any_exact_visible(texts, ["Archive Extract Folder"]), f"archive-extract-folder row missing: {texts}")
        self.assertTrue(any_exact_visible(texts, ["/Download"]), f"archive extract destination did not update to selected path: {texts}")
        reopen_surface_from_default("settings_behavior")
        self.assertTrue(any_exact_visible(self._texts(), ["/Download"]),
                        "archive extract destination did not survive reopening")

    def _edit_and_save_current_file(self, token, require_modified_marker=True):
        start_app_state("text_editor")
        self._tap("Save")
        clean = self._texts()
        self.assertFalse(self._has_pending_save_marker(clean), f"Save did not establish a clean baseline: {clean}")
        before_values = self._editor_text_values()
        self.assertTrue(input_text_near_label(["Main text edit field"], token), "editor field should accept text")
        self._assert_editor_contains(token)
        self.assertNotEqual(before_values, self._editor_text_values(), "typing did not change the editor buffer")
        if require_modified_marker:
            edited = self._texts()
            self.assertTrue(self._has_pending_save_marker(edited), f"editing did not expose a modified state: {edited}")
        self._tap("Save")
        saved = self._texts()
        self.assertFalse(self._has_pending_save_marker(saved), f"Save did not clear the modified state: {saved}")
        self._assert_all_visible(saved, ["Text Editor", "Save"], "editor chrome after Save")
        self._assert_editor_contains(token)

    def test_text_editor_edit_marks_buffer_modified(self):
        start_app_state("text_editor")
        self._tap("Save")
        clean = self._texts()
        self.assertFalse(self._has_pending_save_marker(clean), f"Save did not establish a clean buffer: {clean}")
        before_values = self._editor_text_values()
        self.assertTrue(input_text_near_label(["Main text edit field"], "editor-tool-edit"), "editor field should accept text")
        self._assert_editor_contains("editor-tool-edit")
        self.assertNotEqual(before_values, self._editor_text_values(), "typing did not change the editor buffer")
        edited = self._texts()
        self.assertTrue(self._has_pending_save_marker(edited), f"editing did not expose a modified state: {edited}")

    def test_text_editor_save_clears_modified_state(self):
        self._edit_and_save_current_file("editor-tool-save")

    def test_text_editor_next_result_moves_highlight(self):
        start_app_state("text_editor")
        self._tap("Find")
        overlay = self._texts()
        self.assertTrue(self._search_overlay_visible(), f"Find did not acknowledge by opening the search overlay: {overlay}")
        self.assertTrue(input_text_near_label(["Find query", "Search query field", "Type to search"], "resume"), "search field should accept the public fixture query")
        self._assert_search_contains("resume")
        before = self._texts()
        before_indicators = self._search_position_indicators(before)
        self.assertTrue(before_indicators, f"search did not expose a position-specific progress indicator: {before}")
        self._tap("Next result")
        after = self._texts()
        after_indicators = self._search_position_indicators(after)
        self.assertTrue(after_indicators, f"next-result removed the position-specific progress indicator: {after}")
        self.assertNotEqual(
            before_indicators,
            after_indicators,
            f"next-result did not advance the position-specific progress indicator: before={before_indicators}, after={after_indicators}",
        )
        self._assert_all_visible(after, ["Text Editor", "Save"], "editor chrome after next-result")

    def test_text_editor_find_opens_search_overlay(self):
        start_app_state("text_editor")
        before = self._texts()
        self.assertFalse(self._search_overlay_visible(), f"search overlay was visible before Find: {before}")
        self._tap("Find")
        texts = self._texts()
        self.assertTrue(self._search_overlay_visible(), f"search field missing: {texts}")
        self._assert_all_visible(texts, ["Text Editor", "Save"], "editor context after Find")

    def test_text_editor_monospace_toggles_font_state(self):
        start_app_state("text_editor")
        before = self._control_boolean_state("Monospace font")
        self._tap("Monospace font")
        after = self._control_boolean_state("Monospace font")
        texts = self._texts()
        self.assertTrue(after, f"monospace control did not expose checked/selected accessibility state: {texts}")
        self.assertNotEqual(before, after, f"monospace accessibility state did not change: before={before}, after={after}")
        self.assertTrue(any_visible(texts, ["Text Editor"]), f"monospace toggle left the editor surface: {texts}")

    def test_editor_session_save_persists_after_process_restart(self):
        self._edit_and_save_current_file("editor-session-restart", require_modified_marker=False)
        reopen_surface_from_default("text_editor")
        reopened = self._texts()
        self._assert_all_visible(reopened, ["Text Editor", "Save", "Details"], "editor after process restart")
        self._assert_editor_contains("editor-session-restart")
        self._assert_clean_editor_exits_without_save_prompt()

    def test_editor_session_details_round_trip_preserves_file_context(self):
        self._edit_and_save_current_file("editor-session-details", require_modified_marker=False)
        self._assert_editor_contains("editor-session-details")
        self._tap("Details")
        details = self._texts()
        self.assertTrue(any_visible(details, ["Properties", "Text file properties"]), f"properties surface missing: {details}")
        self.assertTrue(any_visible(details, ["/storage/emulated/0/Alarms/readme.txt"]), f"properties are not bound to readme.txt: {details}")
        hdc_shell("uitest uiInput keyEvent Back", timeout=10)
        time.sleep(1.0)
        editor = self._texts()
        self._assert_all_visible(editor, ["Text Editor", "Save", "Open As"], "editor state after Details Back")
        self._assert_editor_contains("editor-session-details")
        self._assert_clean_editor_exits_without_save_prompt()

    def test_editor_session_open_as_round_trip_preserves_file_context(self):
        self._edit_and_save_current_file("editor-session-open-as", require_modified_marker=False)
        self._tap("Open As")
        choices = self._texts()
        required = ["Text", "Image", "Video", "Audio", "Database", "Other"]
        missing = [label for label in required if not any_visible(choices, [label])]
        self.assertFalse(missing, f"Open As choices missing {missing}: {choices}")
        hdc_shell("uitest uiInput keyEvent Back", timeout=10)
        time.sleep(1.0)
        editor = self._texts()
        self._assert_all_visible(editor, ["Text Editor", "Save", "Details"], "editor state after Open As Back")
        self._assert_editor_contains("editor-session-open-as")
        self._tap("Details")
        details = self._texts()
        self.assertTrue(any_visible(details, ["/storage/emulated/0/Alarms/readme.txt"]), f"Open As rebound the editor to another file: {details}")
        hdc_shell("uitest uiInput keyEvent Back", timeout=10)
        time.sleep(1.0)
        self._assert_clean_editor_exits_without_save_prompt()


if __name__ == "__main__":
    unittest.main()
