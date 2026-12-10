"""Public Markor shell labels and accessibility anchors."""

ROUTE_INTRO = "pages/IntroPage"
ROUTE_PERMISSION = "pages/PermissionPage"
ROUTE_MAIN = "pages/MainPage"
ROUTE_EDITOR = "pages/EditorPage"
ROUTE_SHARE_INTO = "pages/ShareIntoPage"
ROUTE_SETTINGS = "pages/SettingsPage"
ROUTE_SETTINGS_SUB = "pages/SettingsSubPage"

SURFACE_BY_ROUTE = {
    ROUTE_INTRO: "intro",
    ROUTE_PERMISSION: "permission",
    ROUTE_MAIN: "main",
    ROUTE_EDITOR: "editor",
    ROUTE_SHARE_INTO: "share_into",
    ROUTE_SETTINGS: "settings",
}

TAB_NOTEBOOK = 0
TAB_TODO = 1
TAB_QUICKNOTE = 2
TAB_MORE = 3

BOTTOM_NAV_KEYS = {
    "notebook": "nav_notebook",
    "todo": "nav_todo",
    "quicknote": "nav_quicknote",
    "more": "nav_more",
}

FAB_NEW_KEY = "fab_add_new_item"
NOTEBOOK_ROW_LIST_ID = "ui__filesystem_dialog__list"
NOTEBOOK_ROW_TITLE_ID = "opoc_filesystem_item__title"
NOTEBOOK_TOOLBAR_TITLE_KEY = "notebook_toolbar_title"
NOTEBOOK_GO_TO_KEY = "action_go_to"
NOTEBOOK_SEARCH_KEY = "action_search"
NOTEBOOK_SORT_KEY = "action_sort"
NOTEBOOK_SEARCH_INPUT_ID = "notebook_search_input"
NOTEBOOK_SEARCH_INPUT_KEY = "search_documents"
NOTEBOOK_SELECT_ALL_KEY = "action_select_all"
NOTEBOOK_CLEAR_SELECTION_KEY = "action_clear_selection"
NOTEBOOK_DELETE_KEY = "action_delete"
NOTEBOOK_RENAME_KEY = "action_rename"
NOTEBOOK_MOVE_KEY = "action_move"
NOTEBOOK_FAVOURITE_KEY = "action_favourite"
NOTEBOOK_SORT_NAME_ASC_KEY = "sort_name_ascending"
NOTEBOOK_DIALOG_CANCEL_KEY = "dialog_cancel"
NOTEBOOK_DELETE_CONFIRM_KEY = "dialog_confirm_delete"
NOTEBOOK_RENAME_CONFIRM_KEY = "dialog_confirm_rename"
NOTEBOOK_MOVE_CONFIRM_KEY = "dialog_confirm_move"
NOTEBOOK_MOVE_SUB_KEY = "move_destination__sub"
RENAME_INPUT_ID = "rename_dialog__name"

EDITOR_FIELD_ID = "document__fragment__edit__highlighting_editor"
EDITOR_TOOLBAR_TITLE_KEY = "editor_toolbar_title"
EDITOR_UNDO_KEY = "action_undo"
EDITOR_REDO_KEY = "action_redo"
EDITOR_SAVE_KEY = "action_save"
EDITOR_PREVIEW_KEY = "action_preview"
EDITOR_SEARCH_KEY = "action_search"
EDITOR_SEARCH_INPUT_ID = "editor_search_input"
EDITOR_SEARCH_COUNT_KEY = "editor_search_match_count"
EDITOR_PREVIEW_SURFACE_KEY = "editor_preview_surface"
EDITOR_FORMAT_GROUP_KEY = "action_format_group"
ED_WORDWRAP_KEY = "action_wrap_words"

FORMAT_KEYS = {
    "Markdown": "format_option_markdown",
    "Plain Text": "format_option_plain_text",
    "To-Do": "format_option_todo",
}

NFD_NAME_ID = "new_file_dialog__name"
NFD_EXT_ID = "new_file_dialog__ext"
NFD_TYPE_ID = "new_file_dialog__type"
NFD_OK_KEY = "new_file_dialog__ok"
NFD_FOLDER_KEY = "new_file_dialog__folder"
NFD_CANCEL_KEY = "new_file_dialog__cancel"

SHI_EDITOR_ID = "document__fragment__share_into__highlighting_editor"
SHI_LINK_KEY = "share_into_format_link_cb"
SHI_CLIPBOARD_KEY = "pref_key__share_into__clipboard"
SHI_QUICKNOTE_KEY = "pref_key__share_into__quicknote"
SHI_TODO_KEY = "pref_key__share_into__todo"
SHI_RECENT_KEY = "pref_key__share_into__most_recent_document"

SETTINGS_ROOT_TITLE_KEY = "settings_root_title"
SETTINGS_GENERAL_KEY = "pref_category_general_files"
SETTINGS_EDITOR_KEY = "pref_category_editor"
SETTINGS_VIEW_KEY = "pref_category_view_mode"
SETTINGS_FORMAT_MARKDOWN_KEY = "pref_category_format_markdown"
SETTINGS_FORMAT_TODO_KEY = "pref_category_format_todo"
SETTINGS_NOTEBOOK_KEY = "pref_key__notebook_directory"
SETTINGS_START_TAB_KEY = "pref_key__app_start_tab_v2"
SETTINGS_THEME_KEY = "pref_key__app_theme"
SETTINGS_COLOR_KEY = "pref_key__basic_color_scheme_solarized"
SETTINGS_HIGHLIGHT_KEY = "pref_key__is_highlighting_activated"
SETTINGS_PREVIEW_FIRST_KEY = "pref_key__is_preview_first"
SETTINGS_BACKUP_KEY = "pref_key__backup_settings"
SETTINGS_RESTORE_KEY = "pref_key__restore_settings"
SETTINGS_LINK_COLOR_KEY = "pref_key__view_mode_link_color"

MORE_SETTINGS_KEY = "pref_key__more_info__settings"
MORE_SHARE_KEY = "pref_key__more_info__share_into"
MORE_INTRO_KEY = "pref_key__more_info__introduction"
MORE_PERMISSION_KEY = "pref_key__more_info__permission"

INTRO_NEXT_KEY = "intro_next"
INTRO_DONE_KEY = "intro_done"
TODO_PRIORITY_B_KEY = "todotxt_priority__B"
TODO_CLEAR_PRIORITY_KEY = "todotxt_clear_priority"
TODO_CONTEXT_HOME_KEY = "todotxt_context__home"
TODO_PROJECT_VIDEO_KEY = "todotxt_project__video"
TODO_DUE_INPUT_ID = "todotxt_due_date_input"
TODO_CLEAR_DUE_KEY = "todotxt_clear_due"
TODO_SORT_PRIORITY_KEY = "todotxt_sort__priority"
TODO_DIALOG_OK_KEY = "todotxt_action_ok"
PERMISSION_OK_KEY = "spa_yes"
PERMISSION_EXIT_KEY = "spa_exit"
