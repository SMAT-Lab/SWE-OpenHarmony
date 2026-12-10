# -*- coding: utf-8 -*-
"""labels.py — Verbatim, user-observable strings for Quillpad.

Authored device-free in Phase 1 Step 3 from the Android ui_info captures
(view.xml text / content-desc) + ui_specs expected_strings + business specs.
These are USER-FACING labels (toolbar titles, menu items, dialog buttons,
empty-state copy) that survive the Android->Harmony port because they are
product strings, not implementation identifiers.

NO Android class names / resource-ids / package names appear here — only the
text a user reads on screen. The Phase 3 implementation agent re-grounds any
label the Harmony shell renders differently when the tests first RUN.
"""

# ---- Top-level surfaces / toolbar titles -----------------------------------
APP_NAME = "Quillpad"
TITLE_NOTES = "Notes"
TITLE_ARCHIVE = "Archive"
TITLE_DELETED = "Deleted"
TITLE_NOTEBOOKS = "Notebooks"
TITLE_TAGS = "Tags"
TITLE_SETTINGS = "Settings"
TITLE_ABOUT = "About"

# ---- Drawer rows -----------------------------------------------------------
DRAWER_ALL_NOTES = "All Notes"
DRAWER_ARCHIVE = "Archive"
DRAWER_DELETED = "Deleted"
DRAWER_NOTEBOOKS_HEADER = "Notebooks"
DRAWER_YOUR_NOTEBOOKS = "Your Notebooks"
DRAWER_NO_NOTEBOOK = "No Notebook"
DRAWER_TAGS = "Tags"
DRAWER_SETTINGS = "Settings"
DRAWER_ABOUT = "About"
DRAWER_SYNC_SERVICE = "Syncing service"

# ---- Toolbar actions (content-desc on Android; same product wording) -------
ACTION_SEARCH = "Search"
ACTION_SORT_BY = "Sort by"
ACTION_MORE_OPTIONS = "More options"
ACTION_OPEN_DRAWER = "Open navigation drawer"
ACTION_CREATE_LIST = "Create a list"

# ---- Main list overflow / selection overflow -------------------------------
MENU_LAYOUT_MODE = "Layout mode"
MENU_SHOW_HIDDEN = "Show hidden notes"
MENU_SELECT_ALL = "Select All"
MENU_PIN_UNPIN = "Pin / Unpin"
MENU_COMPACT_PREVIEW = "Compact preview"
MENU_FULL_PREVIEW = "Full preview"
MENU_ARCHIVE = "Archive"
MENU_DELETE = "Delete"
MENU_HIDE = "Hide"
MENU_MOVE_TO = "Move to…"
MENU_DUPLICATE = "Duplicate"
MENU_EXPORT = "Export"
MENU_UNARCHIVE = "Unarchive"
MENU_EMPTY_BIN = "Empty bin"

# selection toolbar count text (count substituted at runtime)
SELECTED_ONE_NOTE = "Selected 1 note"

# ---- Per-note context sheet -------------------------------------------------
SHEET_UNPIN = "Unpin"
SHEET_PIN = "Pin"
SHEET_ENABLE_SCREEN_ON = "Enable screen always on"
SHEET_ENABLE_MARKDOWN = "Enable markdown"
SHEET_SHARE = "Share"
SHEET_SELECT_MORE = "Select more…"
SHEET_RESTORE = "Restore"
SHEET_DELETE_PERMANENTLY = "Delete permanently"

# ---- Note editor ------------------------------------------------------------
EDITOR_TITLE_HINT = "Title"
EDITOR_BODY_HINT = "Take a note!"
EDITOR_TASK_HINT = "Task"
EDITOR_NO_NOTEBOOK = "No Notebook"
EDITOR_BIN_READONLY = "Notes inside the bin cannot be edited."
EDITOR_RESTORE = "RESTORE"

# editor overflow menu
ED_CONVERT_TO_LIST = "Convert to list"
ED_CONVERT_TO_NOTE = "Convert to note"
ED_SCREEN_ALWAYS_ON = "Screen always on"
ED_DO_NOT_SYNC = "Do not sync"
ED_CHANGE_COLOR = "Change color"
ED_ENABLE_MARKDOWN = "Enable markdown"
ED_DISABLE_MARKDOWN = "Disable markdown"
ED_TAGS = "Tags"
ED_UNCHECK_ALL = "Uncheck all tasks"
ED_REMOVE_CHECKED = "Remove all checked tasks"

# color dialog
DLG_CHANGE_COLOR = "Change color"
DLG_DONE = "DONE!"
COLOR_GREEN = "Green"
COLOR_BLUE = "Blue"
COLOR_PURPLE = "Purple"

# link / table / image dialogs
DLG_INSERT_LINK = "Insert link"
DLG_FIELD_TEXT = "Text"
DLG_FIELD_URL = "URL"
DLG_CANCEL = "CANCEL"
DLG_INSERT = "INSERT"

# ---- Trash / archive --------------------------------------------------------
DLG_ARE_YOU_SURE = "Are you sure?"
DLG_BIN_WARNING = "All deleted notes will be lost."
DLG_NO = "NO"
DLG_YES = "YES"

# ---- Search -----------------------------------------------------------------
SEARCH_HINT = "Search…"
SEARCH_EMPTY_PLACEHOLDER = "Search results will be displayed here."

# ---- Notebooks / tags dialogs ----------------------------------------------
DLG_NEW_NOTEBOOK = "New notebook"
DLG_NOTEBOOK_NAME = "Notebook name"
DLG_NEW_TAG = "New tag"
DLG_TAG_NAME = "Tag name"
DLG_SAVE = "SAVE"
NB_RENAME = "Rename notebook"
TG_RENAME = "Rename tag"
NAME_UNTITLED = "Untitled"

# ---- Sort options (shared main list + tags) --------------------------------
SORT_TITLE_ASC = "Title (ascending)"
SORT_TITLE_DESC = "Title (descending)"
SORT_CREATED_ASC = "Date created (ascending)"
SORT_CREATED_DESC = "Date created (descending)"
SORT_MODIFIED_ASC = "Date modified (ascending)"
SORT_MODIFIED_DESC = "Date modified (descending)"

# ---- Settings rows / values ------------------------------------------------
SET_GENERAL = "General"
SET_THEME_MODE = "Theme mode"
SET_FOLLOW_SYSTEM = "Follow system"
SET_DARK_THEME_MODE = "Dark theme mode"
SET_COLOR_SCHEME = "Color scheme"
SET_LAYOUT_MODE = "Layout mode"
SET_SORT_BY = "Sort by"
SET_FONT_SIZE = "Text editor/view font size"
SET_BTN_POSITION = "Edit/View note button position"
SET_FLOATING_BUTTON = "Floating button"
SET_DEFAULT_EDITOR_MODE = "Default editor mode"
SET_VIEW_MODE = "View mode"
SET_SHOW_DATE = "Show date created/modified"
SET_DATE_FORMAT = "Date format"
SET_TIME_FORMAT = "Time format"
SET_MOVE_CHECKED = "Move (un)checked items in the lists"
SET_DELETE_NOTES_BIN = "Delete notes in bin"
SET_AFTER_7_DAYS = "After 7 days"
SET_BACKUP_STRATEGY = "Backup strategy for attachments"
SET_GO_TO_SYNC = "Go to sync settings"
SET_NOT_SYNCING = "Currently not syncing"
SET_YES = "Yes"
SET_NO = "No"
SET_GRID = "Grid"
SET_LIST = "List"
THEME_DARK = "Dark"
THEME_LIGHT = "Light"
COLOR_SCHEME_BLUE = "Blue"
COLOR_SCHEME_RED = "Red"

# ---- Sync settings ----------------------------------------------------------
SYNC_HEADER = "Syncing"
SYNC_SERVICE = "Syncing service"
SYNC_DISABLED = "Disabled"
SYNC_NEXTCLOUD = "Nextcloud"
SYNC_FILE_STORAGE = "File Storage"

# ---- About ------------------------------------------------------------------
ABOUT_VERSION = "Version"
ABOUT_WEBSITE = "Website"
ABOUT_DEVELOPER = "Developer"
ABOUT_CONTRIBUTE = "Contribute"
ABOUT_LIBRARIES = "Libraries"

# ---- Seeded note titles (deterministic seed.sql) ---------------------------
NOTE_QUARTERLY = "Quarterly planning"      # pinned, Blue, Work
NOTE_ROADMAP = "Project Roadmap"            # markdown, Green, Work
NOTE_SHOPPING = "Shopping List"             # checklist 5 tasks, Personal
NOTE_DENTIST = "Call the dentist"           # Yellow, Personal, reminder
NOTE_READING = "Reading list"               # no notebook
NOTE_GIFTS = "Gift ideas"                   # Purple, no notebook
NOTE_OLD_MEETING = "Old meeting notes"      # archived, Work
NOTE_ARCHIVED_REFERENCE = "Archived reference"  # second archived row
NOTE_DRAFT = "Draft idea"                   # trashed
NOTE_DISCARDED_OUTLINE = "Discarded outline"    # second trashed row

NOTEBOOK_WORK = "Work"
NOTEBOOK_PERSONAL = "Personal"
TAG_IDEAS = "ideas"
TAG_TODO = "todo"
TAG_URGENT = "urgent"

# main-list order (pinned-first, then modified-desc) per seed documentation
MAIN_LIST_ORDER = [
    NOTE_QUARTERLY, NOTE_ROADMAP, NOTE_SHOPPING,
    NOTE_DENTIST, NOTE_READING, NOTE_GIFTS,
]
# Shopping List checklist tasks in seeded order
SHOPPING_TASKS = ["Milk", "Bread", "Eggs", "Coffee beans", "Olive oil"]
SHOPPING_DONE = ["Milk", "Eggs"]
