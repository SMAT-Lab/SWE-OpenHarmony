"""Page objects that follow documented default-entry navigation paths."""
from __future__ import annotations

from dataclasses import dataclass

try:
    from . import labels as L
    from .helpers import MarkorDriver, ShellContractError
except ImportError:
    import labels as L
    from helpers import MarkorDriver, ShellContractError


@dataclass
class MainPage:
    driver: MarkorDriver

    def open(self) -> "MainPage":
        self.driver.launch_app()
        if not self.driver.is_app_foreground():
            raise ShellContractError(
                "SHELL_CONTRACT_BROKEN: default ability did not keep the Markor bundle in the foreground"
            )
        route = self.driver.current_route()
        if route != L.ROUTE_MAIN:
            raise ShellContractError(
                f"SHELL_CONTRACT_BROKEN: default ability opened {route or '<no public route>'} instead of {L.ROUTE_MAIN}"
            )
        return self

    def switch_tab(self, tab_key: str) -> None:
        if tab_key not in L.BOTTOM_NAV_KEYS.values():
            raise ValueError(f"unknown tab: {tab_key}")
        self.driver.click_by_key(tab_key)
        if not self.driver.is_selected(tab_key):
            raise AssertionError(f"Bottom-navigation click did not select {tab_key}")

    def current_tab(self) -> str:
        for key in L.BOTTOM_NAV_KEYS.values():
            if self.driver.is_selected(key):
                return key
        return ""

    def fab_visible(self) -> bool:
        return self.driver.exists(key=L.FAB_NEW_KEY)

    def open_settings_via_default_path(self) -> "SettingsRootPage":
        self.switch_tab(L.BOTTOM_NAV_KEYS["more"])
        if not self.driver.exists(key=L.MORE_SETTINGS_KEY):
            raise ShellContractError(
                "SHELL_CONTRACT_BROKEN: More lacks the Settings navigation row"
            )
        self.driver.click_by_key(L.MORE_SETTINGS_KEY)
        if not self.driver.exists(key=L.SETTINGS_ROOT_TITLE_KEY):
            raise ShellContractError(
                "SHELL_CONTRACT_BROKEN: More -> Settings did not reach Settings"
            )
        return SettingsRootPage(self.driver)

    def open_share_into_via_default_path(self) -> "ShareIntoPage":
        self.switch_tab(L.BOTTOM_NAV_KEYS["more"])
        if not self.driver.exists(key=L.MORE_SHARE_KEY):
            raise ShellContractError(
                "SHELL_CONTRACT_BROKEN: More lacks the Share into navigation row"
            )
        self.driver.click_by_key(L.MORE_SHARE_KEY)
        if not self.driver.exists(id=L.SHI_EDITOR_ID):
            raise ShellContractError(
                "SHELL_CONTRACT_BROKEN: More -> Share into did not reach the editor"
            )
        return ShareIntoPage(self.driver)

    def open_intro_via_default_path(self) -> "IntroPage":
        self.switch_tab(L.BOTTOM_NAV_KEYS["more"])
        if not self.driver.exists(key=L.MORE_INTRO_KEY):
            raise ShellContractError(
                "SHELL_CONTRACT_BROKEN: More lacks the Introduction navigation row"
            )
        self.driver.click_by_key(L.MORE_INTRO_KEY)
        if not self.driver.exists(key=L.INTRO_NEXT_KEY):
            raise ShellContractError(
                "SHELL_CONTRACT_BROKEN: More -> Introduction is unavailable"
            )
        return IntroPage(self.driver)

    def open_permission_via_default_path(self) -> "PermissionPage":
        self.switch_tab(L.BOTTOM_NAV_KEYS["more"])
        if not self.driver.exists(key=L.MORE_PERMISSION_KEY):
            raise ShellContractError(
                "SHELL_CONTRACT_BROKEN: More lacks the Storage permission navigation row"
            )
        self.driver.click_by_key(L.MORE_PERMISSION_KEY)
        if not self.driver.exists(key=L.PERMISSION_OK_KEY):
            raise ShellContractError(
                "SHELL_CONTRACT_BROKEN: More -> Storage permission is unavailable"
            )
        return PermissionPage(self.driver)


@dataclass
class NotebookPage:
    driver: MarkorDriver

    def open_via_default_path(self) -> "NotebookPage":
        MainPage(self.driver).open().switch_tab(L.BOTTOM_NAV_KEYS["notebook"])
        if "sample.md" not in self.row_titles():
            raise ShellContractError(
                "SHELL_CONTRACT_BROKEN: public notebook fixture is unavailable"
            )
        return self

    def row_titles(self) -> list[str]:
        return self.driver.list_row_titles()

    def tap_row(self, name: str) -> "EditorPage":
        if self.row_titles().count(name) != 1:
            raise ShellContractError(
                f"SHELL_CONTRACT_BROKEN: notebook row identity is not unique: {name}"
            )
        self.driver.click_row_by_title(name)
        if not (
            self.driver.exists(id=L.EDITOR_FIELD_ID)
            or self.driver.exists(key=L.EDITOR_PREVIEW_SURFACE_KEY)
        ):
            raise ShellContractError(
                f"SHELL_CONTRACT_BROKEN: notebook row {name} did not open the editor"
            )
        return EditorPage(self.driver)

    def open_folder(self, name: str, expected_row: str = "") -> "NotebookPage":
        if self.row_titles().count(name) != 1:
            raise ShellContractError(
                f"SHELL_CONTRACT_BROKEN: notebook folder identity is not unique: {name}"
            )
        self.driver.click_row_by_title(name)
        if not self.driver.exists(id=L.NOTEBOOK_ROW_LIST_ID):
            raise ShellContractError(
                f"SHELL_CONTRACT_BROKEN: notebook folder {name} did not open"
            )
        if expected_row and expected_row not in self.row_titles():
            raise ShellContractError(
                f"SHELL_CONTRACT_BROKEN: folder {name} lacks public row {expected_row}"
            )
        return self

    def long_press_row(self, name: str) -> "NotebookSelection":
        if self.row_titles().count(name) != 1:
            raise ShellContractError(
                f"SHELL_CONTRACT_BROKEN: notebook row identity is not unique: {name}"
            )
        before = self.driver.selection_count() if self.driver.exists(key=L.NOTEBOOK_CLEAR_SELECTION_KEY) else None
        self.driver.long_click_row_by_title(name)
        if not self.driver.exists(key=L.NOTEBOOK_CLEAR_SELECTION_KEY):
            raise AssertionError(f"Long press did not enter selection mode for {name}")
        selected, _ = self.driver.selection_count()
        if selected < 1 or (before is not None and self.driver.selection_count() == before):
            raise AssertionError(f"Long press did not acknowledge selection of {name}")
        return NotebookSelection(self.driver)

    def open_new_file_dialog(self) -> "NewFileDialog":
        self.driver.click_by_key(L.FAB_NEW_KEY)
        if not self.driver.exists(id=L.NFD_NAME_ID):
            raise AssertionError("Notebook FAB did not open the required New File dialog")
        return NewFileDialog(self.driver)

    def search(self, query: str) -> None:
        self.driver.click_by_key(L.NOTEBOOK_SEARCH_KEY)
        if self.driver.exists(id=L.NOTEBOOK_SEARCH_INPUT_ID):
            self.driver.set_text_by_id(L.NOTEBOOK_SEARCH_INPUT_ID, query)
        elif self.driver.exists(key=L.NOTEBOOK_SEARCH_INPUT_KEY):
            self.driver.set_text_by_key(L.NOTEBOOK_SEARCH_INPUT_KEY, query)
        else:
            raise ShellContractError(
                "SHELL_CONTRACT_BROKEN: notebook search lacks its public input control"
            )

    def open_sort(self) -> None:
        self.driver.click_by_key(L.NOTEBOOK_SORT_KEY)
        if not self.driver.exists(key=L.NOTEBOOK_SORT_NAME_ASC_KEY):
            raise ShellContractError(
                "SHELL_CONTRACT_BROKEN: notebook sort lacks its public name-order choice"
            )

    def open_virtual_folder(self, name: str) -> None:
        self.driver.click_by_key(L.NOTEBOOK_GO_TO_KEY)
        key = f"virtual_folder__{name.casefold()}"
        if not self.driver.exists(key=key):
            raise ShellContractError(
                f"SHELL_CONTRACT_BROKEN: Go to lacks public virtual-folder identity {key}"
            )
        self.driver.click_by_key(key)
        if self.driver.current_title() != name:
            raise AssertionError(f"Virtual-folder choice did not activate {name}")


@dataclass
class NotebookSelection:
    driver: MarkorDriver

    def count(self) -> tuple[int, int]:
        return self.driver.selection_count()

    def select_all(self) -> None:
        before = self.count()
        self.driver.click_by_key(L.NOTEBOOK_SELECT_ALL_KEY)
        if self.count() == before:
            raise AssertionError("Select-all action did not change the selection count")

    def clear(self) -> None:
        self.driver.click_by_key(L.NOTEBOOK_CLEAR_SELECTION_KEY)
        if self.driver.exists(key=L.NOTEBOOK_CLEAR_SELECTION_KEY):
            selected, _ = self.count()
            if selected != 0:
                raise AssertionError("Clear-selection action left selected rows")

    def open_delete_confirmation(self) -> None:
        self.driver.click_by_key(L.NOTEBOOK_DELETE_KEY)
        if not self.driver.exists(key=L.NOTEBOOK_DELETE_CONFIRM_KEY):
            raise AssertionError("Delete action did not open its public confirmation")

    def cancel_delete(self) -> None:
        self.driver.click_by_key(L.NOTEBOOK_DIALOG_CANCEL_KEY)
        if self.driver.exists(key=L.NOTEBOOK_DELETE_CONFIRM_KEY):
            raise AssertionError("Cancel did not dismiss delete confirmation")

    def delete(self, confirm: bool) -> None:
        self.open_delete_confirmation()
        if confirm:
            self.driver.click_by_key(L.NOTEBOOK_DELETE_CONFIRM_KEY)
            if self.driver.exists(key=L.NOTEBOOK_DELETE_CONFIRM_KEY):
                raise AssertionError("Delete confirmation did not dismiss")
        else:
            self.cancel_delete()

    def rename(self, name: str) -> None:
        self.driver.click_by_key(L.NOTEBOOK_RENAME_KEY)
        self.driver.set_text_by_id(L.RENAME_INPUT_ID, name)
        self.driver.click_by_key(L.NOTEBOOK_RENAME_CONFIRM_KEY)
        if self.driver.exists(key=L.NOTEBOOK_RENAME_CONFIRM_KEY):
            raise AssertionError("Rename confirmation did not dismiss")

    def move_to_sub(self) -> None:
        self.driver.click_by_key(L.NOTEBOOK_MOVE_KEY)
        self.driver.click_by_key(L.NOTEBOOK_MOVE_SUB_KEY)
        self.driver.click_by_key(L.NOTEBOOK_MOVE_CONFIRM_KEY)
        if self.driver.exists(key=L.NOTEBOOK_MOVE_CONFIRM_KEY):
            raise AssertionError("Move confirmation did not dismiss")

    def add_to_favourites(self) -> None:
        self.driver.click_by_key(L.NOTEBOOK_FAVOURITE_KEY)


@dataclass
class NewFileDialog:
    driver: MarkorDriver

    def set_name(self, name: str) -> None:
        self.driver.set_text_by_id(L.NFD_NAME_ID, name)
        if self.driver.get_text_by_id(L.NFD_NAME_ID) != name:
            raise AssertionError("New-file name input did not retain its live value")

    def select_format(self, label: str) -> None:
        before = self.extension()
        self.driver.click_by_id(L.NFD_TYPE_ID)
        self.driver.click_by_text(label)
        if self.extension() == before and label != "Markdown":
            raise AssertionError(f"Format selection did not update extension for {label}")

    def extension(self) -> str:
        return self.driver.get_text_by_id(L.NFD_EXT_ID)

    def confirm_file(self) -> None:
        self.driver.click_by_key(L.NFD_OK_KEY)

    def confirm_folder(self) -> None:
        self.driver.click_by_key(L.NFD_FOLDER_KEY)

    def cancel(self) -> None:
        self.driver.click_by_key(L.NFD_CANCEL_KEY)


@dataclass
class EditorPage:
    driver: MarkorDriver

    def back_to_notebook(self) -> None:
        for _ in range(2):
            self.driver.press_back()
            if self.driver.current_route() == L.ROUTE_MAIN:
                return
        raise AssertionError("Back navigation must return from Editor to Notebook")

    def text(self) -> str:
        return self.driver.editor_text()

    def set_text(self, body: str) -> None:
        self.driver.set_editor_text(body)

    def cursor_line(self, index: int) -> None:
        self.driver.set_cursor_line(index)

    def save(self) -> None:
        self.driver.click_by_key(L.EDITOR_SAVE_KEY)

    def open_format(self) -> None:
        self.driver.click_by_key("action_overflow")
        self.driver.click_by_text("File Settings")

    def select_format(self, label: str) -> None:
        self.open_format()
        self.driver.click_by_key(L.FORMAT_KEYS[label])

    def format_selected(self, label: str) -> bool:
        self.open_format()
        return self.driver.is_checked(L.FORMAT_KEYS[label])

    def word_wrap(self) -> bool:
        self.driver.click_by_key("action_overflow")
        return self.driver.is_checked(L.ED_WORDWRAP_KEY)

    def toggle_word_wrap(self) -> None:
        self.driver.click_by_key("action_overflow")
        self.driver.click_by_key(L.ED_WORDWRAP_KEY)

    def search(self, query: str) -> None:
        self.driver.click_by_key(L.EDITOR_SEARCH_KEY)
        self.driver.set_text_by_id(L.EDITOR_SEARCH_INPUT_ID, query)

    def run_action(self, key: str) -> None:
        self.driver.click_action_button(key)


@dataclass
class SettingsRootPage:
    driver: MarkorDriver

    def open_general(self) -> "SettingsSubPage":
        if not self.driver.exists(key=L.SETTINGS_GENERAL_KEY):
            raise ShellContractError(
                "SHELL_CONTRACT_BROKEN: Settings lacks the General navigation row"
            )
        self.driver.click_by_key(L.SETTINGS_GENERAL_KEY)
        if not self.driver.exists(key=L.SETTINGS_NOTEBOOK_KEY):
            raise AssertionError("General settings did not expose required preference rows")
        return SettingsSubPage(self.driver)

    def open_editor(self) -> "SettingsSubPage":
        if not self.driver.exists(key=L.SETTINGS_EDITOR_KEY):
            raise ShellContractError(
                "SHELL_CONTRACT_BROKEN: Settings lacks the Editor Settings navigation row"
            )
        self.driver.click_by_key(L.SETTINGS_EDITOR_KEY)
        if not self.driver.exists(key=L.SETTINGS_HIGHLIGHT_KEY):
            raise AssertionError("Editor settings did not expose required preference rows")
        return SettingsSubPage(self.driver)

    def open_view(self) -> "SettingsSubPage":
        if not self.driver.exists(key=L.SETTINGS_VIEW_KEY):
            raise ShellContractError(
                "SHELL_CONTRACT_BROKEN: Settings lacks the View navigation row"
            )
        self.driver.click_by_key(L.SETTINGS_VIEW_KEY)
        if not self.driver.exists(key=L.SETTINGS_PREVIEW_FIRST_KEY):
            raise AssertionError("View settings did not expose required preference rows")
        return SettingsSubPage(self.driver)

    def open_todo_format(self) -> "SettingsSubPage":
        if not self.driver.exists(key=L.SETTINGS_FORMAT_TODO_KEY):
            raise ShellContractError(
                "SHELL_CONTRACT_BROKEN: Settings lacks the To-Do format navigation row"
            )
        self.driver.click_by_key(L.SETTINGS_FORMAT_TODO_KEY)
        if not self.driver.exists(text="Additional projects and contexts"):
            raise AssertionError("To-Do format settings did not expose required controls")
        return SettingsSubPage(self.driver)


@dataclass
class SettingsSubPage:
    driver: MarkorDriver

    def choose(self, row_key: str, value: str) -> None:
        before = self.row_texts(row_key)
        self.driver.click_by_key(row_key)
        after_click = self.row_texts(row_key)
        # Portable shells may implement a finite preference as an inline cycle
        # instead of opening a choice dialog. Accept it only when the public row
        # itself visibly commits the requested value.
        if value in after_click and after_click != before:
            return
        self.driver.click_by_text_within_key("settings_choice_dialog", value)
        after = self.row_texts(row_key)
        if value not in after or after == before:
            raise AssertionError(
                f"Settings choice {value!r} was not committed to {row_key}"
            )

    def row_texts(self, row_key: str) -> list[str]:
        return self.driver.texts_for_key(row_key)


@dataclass
class ShareIntoPage:
    driver: MarkorDriver

    def enter_text(self, text: str) -> None:
        self.driver.set_text_by_id(L.SHI_EDITOR_ID, text)
        # Input leaves the software keyboard covering the lower destination
        # rows. Dismiss only that transient surface; the Share Into route and
        # entered draft remain unchanged and are verified by the caller.
        self.driver.press_back()

    def text(self) -> str:
        return self.driver.get_text_by_id(L.SHI_EDITOR_ID)

    def toggle_format_link(self) -> None:
        self.driver.click_by_key(L.SHI_LINK_KEY)

    def choose(self, key: str) -> None:
        self.driver.click_by_key(key)


@dataclass
class IntroPage:
    driver: MarkorDriver

    def complete(self, max_pages: int = 10) -> None:
        for _ in range(max_pages):
            if self.driver.exists(key=L.INTRO_DONE_KEY):
                self.driver.click_by_key(L.INTRO_DONE_KEY)
                if self.driver.current_route() != L.ROUTE_PERMISSION:
                    raise AssertionError("Introduction completion did not route to permission")
                return
            if not self.driver.exists(key=L.INTRO_NEXT_KEY):
                raise ShellContractError(
                    "SHELL_CONTRACT_BROKEN: Introduction lacks Next or Done"
                )
            self.driver.click_by_key(L.INTRO_NEXT_KEY)
        raise AssertionError("Introduction did not expose Done within the public page bound")


@dataclass
class PermissionPage:
    driver: MarkorDriver

    def accept(self) -> None:
        self.driver.click_by_key(L.PERMISSION_OK_KEY)

    def exit(self) -> None:
        self.driver.click_by_key(L.PERMISSION_EXIT_KEY)
