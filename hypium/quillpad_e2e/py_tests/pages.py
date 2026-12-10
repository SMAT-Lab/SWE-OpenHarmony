# -*- coding: utf-8 -*-
"""pages.py — Navigation + page-reach helpers for Quillpad (Hypium).

ALL navigation lives here (project 4-file convention). Tests never embed raw
nav steps; they call these page objects. Selectors are grounded on the Android
ui_info captures (verbatim user-facing strings) and tolerant to the Harmony
shell Phase 2 will build — the Phase 3 implementation agent re-grounds any
selector that the real Harmony dump renders differently when the tests RUN.

Device-free authoring: NO uitest dump is performed here at authoring time.
Runtime device + bundle come from env (never hardcoded serials/ports).
"""
import os
import subprocess as _subprocess
from pathlib import Path

try:
    from . import labels as L
    from . import helpers as h
except ImportError:
    import labels as L
    import helpers as h

BUNDLE_NAME = os.environ.get("QUILLPAD_BUNDLE", "io.github.quillpad")
ABILITY_NAME = os.environ.get("QUILLPAD_ABILITY", "EntryAbility")

# Optional HAP path: env override, else __file__-relative .build/ default.
_DEFAULT_HAP = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
    ".build", "quillpad.hap",
)
HAP_PATH = os.environ.get("QUILLPAD_CLONE_HAP", _DEFAULT_HAP)

def _hdc_bin():
    for key in ('HDC', 'HDC_PATH', 'HDC_BIN'):
        if os.environ.get(key):
            return os.environ[key]
    home = os.environ.get('DEVECO_STUDIO_HOME')
    if home:
        root = Path(home)
        for cand in (
            root / 'sdk' / 'default' / 'openharmony' / 'toolchains' / 'hdc.exe',
            root / 'sdk' / 'default' / 'openharmony' / 'toolchains' / 'hdc',
        ):
            if cand.exists():
                return str(cand)
    return 'hdc'


_HDC = _hdc_bin()


def target_device():
    configured = os.environ.get("TARGET_DEVICE")
    if configured:
        return configured
    completed = _subprocess.run(
        [_HDC, "list", "targets"], capture_output=True, text=True,
        encoding="utf-8", errors="replace", timeout=10,
    )
    targets = [
        line.strip() for line in completed.stdout.splitlines()
        if line.strip() and "Empty" not in line
    ]
    if not targets:
        raise RuntimeError("INFRASTRUCTURE_FAILURE: no connected HarmonyOS target")
    return targets[0]


_DEVICE_SN = target_device()


def text(s):
    """BY selector by visible text (re-grounded in Phase 3 if needed).

    Wraps the hypium BY.text selector so the assertion utilities can recover
    the original label and fall back to a hint/dump search when the anchor
    renders as a TextInput placeholder instead of a Text node."""
    from hypium import BY
    sel = BY.text(s)
    try:
        sel.__quillpad_label = s  # type: ignore[attr-defined]
    except Exception:
        pass
    return sel


def key(k):
    """BY selector by component key/id (Harmony 'key' attr)."""
    from hypium import BY
    sel = BY.key(k)
    try:
        sel.__quillpad_key = k  # type: ignore[attr-defined]
    except Exception:
        pass
    return sel


class Pages:
    """Page-object navigation. Construct with the hypium driver."""

    def __init__(self, driver):
        self.d = driver

    # ----- process lifecycle (PRIMARY isolation) ---------------------------
    def force_stop(self):
        """Kill the app process so the next start is a clean onCreate."""
        self.d.shell("aa force-stop %s" % BUNDLE_NAME)

    def launch_clean(self, params=None):
        """Force-stop and relaunch with documented public parameters only."""
        self.force_stop()
        cmd = "aa start -b %s -a %s" % (BUNDLE_NAME, ABILITY_NAME)
        if params:
            allowed = {"benchmark_surface", "benchmark_fixture"}
            for k, v in params.items():
                if k not in allowed:
                    raise AssertionError("undocumented launch parameter: %s" % k)
                cmd += " --ps %s %s" % (k, v)
        self.d.shell(cmd)
        self.d.wait(1.5)

    def launch_fresh_install(self, params=None):
        """Reset app data through bundle manager and enter through the launcher."""
        self.force_stop()
        self.d.shell("bm clean -n %s -d" % BUNDLE_NAME)
        cmd = "aa start -b %s -a %s" % (BUNDLE_NAME, ABILITY_NAME)
        if params:
            allowed = {"benchmark_surface", "benchmark_fixture"}
            for k, v in params.items():
                if k not in allowed:
                    raise AssertionError("undocumented launch parameter: %s" % k)
                cmd += " --ps %s %s" % (k, v)
        self.d.shell(cmd)
        self.d.wait(1.5)

    def relaunch_existing(self):
        """Relaunch without a seed or route parameter for persistence checks."""
        self.launch_clean()

    # ----- main list --------------------------------------------------------
    def assert_on_main_list(self):
        self.d.wait_for_component(text(L.TITLE_NOTES), timeout=5)

    def open_drawer(self):
        # Ensure the nav icon is present+clickable before touching (cold-launch
        # race seen when this is the first action after fresh_start).
        try:
            self.d.wait_for_component(key("toolbar_nav"), timeout=3)
        except Exception:
            pass
        self.d.touch(key("toolbar_nav"))  # re-grounded P3
        # Drawer slides in over ~250ms; wait for an anchored row to appear
        # before returning so the caller's touch(label) lands.
        try:
            self.d.wait_for_component(text("All Notes"), timeout=5)
        except Exception:
            pass
        self.d.wait(0.5)

    def open_search(self):
        # Idempotent: if already on the search screen, do not re-enter.
        destinations = (key('search_input'), text(L.SEARCH_EMPTY_PLACEHOLDER))
        if any(h.exists(self.d, selector, timeout=0) for selector in destinations):
            return
        last_error = None
        for attempt in range(2):
            try:
                h.required_touch(self.d, key('toolbar_search'), 'open Search')
                for _ in range(6):
                    if any(h.exists(self.d, selector, timeout=0.5)
                           for selector in destinations):
                        return
                    h._dump_layout_body(self.d)
                last_error = h.LocatorOrSyncError(
                    'action delivered but Search destination was not acknowledged')
            except h.LocatorOrSyncError as exc:
                last_error = exc
            except h.ImplementationFailure:
                raise
            if attempt == 0:
                # Retry only when a freshly resolved source proves the first tap
                # did not leave the main toolbar.
                if not h._dump_layout_body(self.d):
                    break
                if any(h.exists(self.d, selector, timeout=0.5)
                       for selector in destinations):
                    return
                if not h.exists(self.d, key('toolbar_search'), timeout=0.5):
                    break
        raise last_error or h.LocatorOrSyncError(
            'Search action had no acknowledged destination')

    def open_sort_menu(self):
        self._tap_toolbar('toolbar_sort')
        self.d.wait(0.3)

    def open_overflow(self):
        self.d.touch(key('toolbar_more'))
        self.d.wait(0.3)

    def md_toolbar_tap(self, btn_key):
        """Deliver a required markdown control; callers assert its mutation."""
        h.required_touch(self.d, key(btn_key), 'invoke markdown action ' + btn_key)
        self.d.wait(0.3)

    def tap_overflow_row(self, label):
        """Tap a row by label inside the editor overflow PopupMenu."""
        try:
            self.d.wait_for_component(text(label), timeout=3)
        except Exception:
            pass
        self.d.touch(text(label))
        self.d.wait(0.5)

    def tap_checklist_add_task(self):
        """Tap the checklist add-task affordance."""
        try:
            self.d.wait_for_component(key('checklist_add_task'), timeout=3)
        except Exception:
            pass
        self.d.touch(key('checklist_add_task'))
        self.d.wait(0.4)

    def tap_task_checkbox(self, index):
        """Tap the checkbox of the Nth task in the open checklist."""
        base = 'task_checkbox_' + str(index)
        candidates = (base, base + '_unchecked', base + '_checked')
        for kid in candidates:
            if h.exists(self.d, key(kid), timeout=0):
                h.required_touch(self.d, key(kid),
                                 'toggle checklist task at index %d' % index)
                self.d.wait(0.4)
                return
        raise h.LocatorOrSyncError(
            'no public checkbox state key for checklist task index %d' % index)

    def swipe_task_left(self, task_text):
        """Swipe one uniquely named task left past half of its live row width."""
        tasks = h.task_text_order(self.d)
        if tasks.count(task_text) != 1:
            raise h.LocatorOrSyncError(
                'task swipe requires one unique live row for %r; found %d'
                % (task_text, tasks.count(task_text)))
        row_key = 'task_row_' + str(tasks.index(task_text))
        bounds = h.component_bounds(self.d, row_key)
        if (not isinstance(bounds, tuple) or len(bounds) != 4 or
                any(isinstance(value, bool) or not isinstance(value, int)
                    for value in bounds)):
            raise h.LocatorOrSyncError(
                'task swipe requires valid live bounds for %s' % row_key)
        left, top, right, bottom = bounds
        width = right - left
        height = bottom - top
        if width <= 1 or height <= 0:
            raise h.LocatorOrSyncError(
                'task swipe requires positive live bounds for %s: %r'
                % (row_key, bounds))
        inset = max(1, width // 10)
        start = (right - inset, top + height // 2)
        end = (left + inset, top + height // 2)
        if start[0] - end[0] <= width // 2:
            raise h.LocatorOrSyncError(
                'task row is too narrow for a past-half swipe: %r' % (bounds,))
        try:
            self.d.drag(start, end)
        except Exception as exc:
            raise h.LocatorOrSyncError(
                'horizontal task swipe failed for %r: %s' % (task_text, exc)) from exc
        self.d.wait(0.4)

    def archive_overflow_open(self):
        """Open Archive's overflow PopupMenu (Archive uses select_more IconButton)."""
        try:
            self.d.wait_for_component(text(L.DRAWER_ARCHIVE), timeout=0)
        except Exception:
            pass
        # The Archive topbar trailing 'select_more' icon opens overflow.
        try:
            self.d.touch(key('toolbar_more'))
        except Exception:
            # Fallback: the archive topbar uses an unkeyed icon button after search.
            pass
        self.d.wait(0.4)

    def trash_overflow_open(self):
        """Open Trash's overflow PopupMenu."""
        try:
            self.d.touch(key('toolbar_more'))
        except Exception:
            pass
        self.d.wait(0.4)

    def go_back_to_main(self, acknowledge=False):
        """System back until main list visible (max 5 attempts)."""
        for _ in range(5):
            if h.exists(self.d, text(L.TITLE_NOTES), timeout=0):
                if acknowledge:
                    h.assert_transition_acknowledged(self.d, key('toolbar_nav'), 'return to keyed All Notes toolbar')
                return
            try:
                if h.exists(self.d, key('editor_back'), timeout=0):
                    h.required_touch(self.d, key('editor_back'),
                                     'leave editor through its save-aware back control')
                else:
                    self.d.go_back()
            except Exception:
                pass
            self.d.wait(0.4)
        if acknowledge:
            h.assert_transition_acknowledged(self.d, key('toolbar_nav'), 'return to keyed All Notes toolbar')

    def _tap_toolbar(self, key_id):
        # Toolbar IconButton keyed via IconButton.keyId; wait for it to be
        # present+clickable before touching (cold launch may still be settling
        # after assert_on_main_list's title-only gate).
        try:
            self.d.wait_for_component(key(key_id), timeout=3)
        except Exception:
            pass
        self.d.touch(key(key_id))

    def tap_fab_new_note(self):
        # Idempotent: if already on the editor screen, do not re-tap FAB (the
        # editor has no fab_create_note control; re-entry would falsely fail).
        if h.exists(self.d, text(L.EDITOR_BODY_HINT), timeout=0):
            return
        try:
            self.d.wait_for_component(key("fab_create_note"), timeout=3)
            self.d.touch(key("fab_create_note"))
        except Exception:
            # fall back: ensure main list scrolled to top so FAB is visible
            self.d.drag((654, 864), (654, 2016))
            self.d.wait(0.3)
            self.d.wait_for_component(key("fab_create_note"), timeout=3)
            self.d.touch(key("fab_create_note"))
        self.d.wait(0.5)

    def tap_create_list(self):
        self.d.touch(self._toolbar_action(L.ACTION_CREATE_LIST))
        self.d.wait(0.5)

    def _note_identity(self, title, surface):
        note_id = h.get_note_id_by_title(self.d, title, surface)
        if note_id < 0:
            raise h.LocatorOrSyncError(
                'no exact public %s row identity for note %r' % (surface, title))
        return note_id

    def open_note(self, title):
        note_id = self._note_identity(title, 'main')
        card_key = 'note_card_' + str(note_id)
        h.required_touch(self.d, key(card_key),
                         'open main-list note %r' % title)
        # Route changes after persisted preference reload can take an extra
        # render frame; do not inspect the outgoing list tree immediately.
        self.d.wait(0.4)
        h.assert_key_absent(
            self.d, card_key,
            'note-row tap did not leave the list for %r' % title)
        if not (h.exists(self.d, key('editor_pin'), timeout=3) or
                h.exists(self.d, key('checklist_add_task'), timeout=3)):
            raise h.LocatorOrSyncError(
                'note-row tap had no acknowledged editor destination for %r' % title)

    def long_press_note(self, title, surface='main'):
        prefix = {'main': 'note_card_', 'archive': 'archive_card_',
                  'trash': 'trash_card_'}.get(surface)
        if not prefix:
            raise h.LocatorOrSyncError('unsupported note-list surface: %s' % surface)
        note_id = self._note_identity(title, surface)
        h.required_long_click(self.d, key(prefix + str(note_id)),
                              'open context actions for exact %s note %r'
                              % (surface, title))
        self.d.wait(0.4)

    def _toolbar_action(self, desc):
        # Legacy: map action label -> key id. Toolbar IconButton is keyed.
        mapping = {
            L.ACTION_SEARCH: 'toolbar_search',
            L.ACTION_SORT_BY: 'toolbar_sort',
            L.ACTION_MORE_OPTIONS: 'toolbar_more',
        }
        kid = mapping.get(desc)
        if kid:
            return key(kid)
        # content-desc on Android -> text/key on Harmony; re-grounded P3.
        return text(desc)

    # ----- drawer navigation -----------------------------------------------
    # Maps a drawer row label -> the .key('drawer_row_<route>') assigned in
    # NavDrawer.ets. Lets the test swipe-scroll to reach off-screen rows
    # (Settings/About/Your Notebooks) without depending on text visibility.
    _DRAWER_ROUTE_BY_LABEL = {
        'All Notes': 'main',
        'Archive': 'archive',
        'Deleted': 'trash',
        'Your Notebooks': 'notebooks',
        'Tags': 'tags',
        'Settings': 'settings',
        'About': 'about',
    }

    def drawer_to(self, row_label):
        """Open drawer and tap a destination row (text or keyed)."""
        route = self._DRAWER_ROUTE_BY_LABEL.get(row_label)
        kid = 'drawer_row_' + route if route else None
        last_err = None
        for attempt in range(2):
            self.open_drawer()
            self.d.wait(0.6)
            if kid:
                try:
                    self.d.wait_for_component(key(kid), timeout=2)
                    self.d.touch(key(kid))
                    self.d.wait(0.6)
                    return
                except Exception as e:
                    last_err = e
                    # Row likely off-screen in the drawer Scroll column: drag
                    # up (vertical swipe) and retry up to 4 times.
                    for _ in range(4):
                        self.d.drag((392, 2160), (392, 1008))
                        self.d.wait(0.4)
                        try:
                            self.d.wait_for_component(key(kid), timeout=1)
                            self.d.touch(key(kid))
                            self.d.wait(0.6)
                            return
                        except Exception as e2:
                            last_err = e2
                            continue
            # Fallback: visible-text tap (works for top-of-drawer rows).
            try:
                self.d.wait_for_component(text(row_label), timeout=2)
                self.d.touch(text(row_label))
                self.d.wait(0.6)
                return
            except Exception as e3:
                last_err = e3
                # dismiss drawer before retrying open
                try:
                    self.d.go_back()
                except Exception:
                    pass
                self.d.wait(0.4)
        # All attempts failed; raise the last error so the test classifies it.
        raise last_err if last_err else RuntimeError('drawer_to failed: ' + row_label)

    def go_archive(self):
        if h.exists(self.d, text(L.TITLE_ARCHIVE), timeout=0):
            return
        self.drawer_to(L.DRAWER_ARCHIVE)
        self.d.wait_for_component(text(L.TITLE_ARCHIVE), timeout=5)

    def go_trash(self):
        if h.exists(self.d, text(L.TITLE_DELETED), timeout=0):
            return
        self.drawer_to(L.DRAWER_DELETED)
        self.d.wait_for_component(text(L.TITLE_DELETED), timeout=5)

    def go_notebooks(self):
        if h.exists(self.d, text(L.TITLE_NOTEBOOKS), timeout=0):
            return
        self.drawer_to(L.DRAWER_YOUR_NOTEBOOKS)
        self.d.wait_for_component(text(L.TITLE_NOTEBOOKS), timeout=5)

    def go_tags(self):
        if h.exists(self.d, text(L.TITLE_TAGS), timeout=0):
            return
        self.drawer_to(L.DRAWER_TAGS)
        self.d.wait_for_component(text(L.TITLE_TAGS), timeout=5)

    def go_settings(self):
        if h.exists(self.d, text(L.TITLE_SETTINGS), timeout=0):
            return
        self.drawer_to(L.DRAWER_SETTINGS)
        self.d.wait_for_component(text(L.TITLE_SETTINGS), timeout=5)

    def go_about(self):
        if h.exists(self.d, text(L.TITLE_ABOUT), timeout=0):
            return
        self.drawer_to(L.DRAWER_ABOUT)
        self.d.wait_for_component(text(L.TITLE_ABOUT), timeout=5)

    def open_notebook_filtered(self, notebook):
        self.drawer_to(notebook)
        self.d.wait(0.6)

    # ----- generic back / up -----------------------------------------------
    def back(self):
        self.d.go_back()
        self.d.wait(0.4)

    # ----- editor -----------------------------------------------------------
    def editor_overflow(self):
        # Editor toolbar's overflow IconButton is keyed 'editor_more'.
        try:
            self.d.wait_for_component(key('editor_more'), timeout=3)
            self.d.touch(key('editor_more'))
        except Exception:
            self.d.touch(self._toolbar_action(L.ACTION_MORE_OPTIONS))
        self.d.wait(0.4)

    def editor_overflow_to(self, item_label):
        if not h.exists(self.d, text(item_label), timeout=0):
            if not h.exists(self.d, text('Convert to list'), timeout=0):
                self.editor_overflow()
            for _ in range(8):
                if h.exists(self.d, text(item_label), timeout=0):
                    break
                try:
                    self.d.swipe('UP', distance=50, start_point=(0.72, 0.76))
                except Exception:
                    self.d.drag((942, 2189), (942, 1094))
                self.d.wait(0.2)
        return h.exists(self.d, text(item_label), timeout=2)

    def editor_tap_pin(self):
        try:
            self.d.wait_for_component(key('editor_pin'), timeout=3)
            self.d.touch(key('editor_pin'))
        except Exception:
            # Fallback: long-click via screen coordinate would be brittle;
            # the keyed IconButton is the canonical selector.
            raise
        self.d.wait(0.4)

    def editor_tap_menu(self, item_label):
        self.editor_overflow()
        try:
            self.d.wait_for_component(text(item_label), timeout=3)
        except Exception:
            pass
        self.d.touch(text(item_label))
        self.d.wait(0.5)

    def editor_change_mode(self):
        self.d.touch(key("fab_change_mode"))
        self.d.wait(0.4)

    def editor_back(self):
        # Editor top toolbar back IconButton is unkeyed (first toolbar child);
        # but the editor also returns to the list via system back. Use
        # go_back; Index.onBackPress pops AppState's back stack.
        self.d.go_back()
        self.d.wait(0.5)

    # ----- archive / trash open note ---------------------------------------
    def open_archive_note(self, title):
        note_id = self._note_identity(title, 'archive')
        h.required_touch(self.d, key('archive_card_' + str(note_id)),
                         'open exact archived note %r' % title)
        h.assert_transition_acknowledged(
            self.d, key('editor_pin'), 'open editable archived note %r' % title)

    def open_trash_note(self, title):
        note_id = self._note_identity(title, 'trash')
        h.required_touch(self.d, key('trash_card_' + str(note_id)),
                         'open exact deleted note %r' % title)
        h.assert_transition_acknowledged(
            self.d, text(L.EDITOR_BIN_READONLY),
            'open view-only deleted note %r' % title)

    # ----- notebooks -------------------------------------------------------
    def notebook_open_create_dialog(self):
        # NotebooksPage list toolbar add IconButton is keyed
        # 'toolbar_notebook_add'; tapping it opens the 'notebook_create'
        # InputDialogCard with 'notebook_name_input' + 'notebook_save' keys.
        h.required_touch(self.d, key('toolbar_notebook_add'),
                         'open create-notebook dialog')
        self.d.wait(0.5)
        if not h.exists(self.d, key('notebook_name_input'), timeout=3):
            raise h.ImplementationFailure('create-notebook dialog did not expose its name input')

    def notebook_set_name_and_save(self, name):
        # The TextInput is keyed 'notebook_name_input'; SAVE is 'notebook_save'.
        # Replace the complete live value and dismiss the IME before Save.
        previous = h.get_field_text(self.d, 'notebook_name_input')
        h.required_replace_text_and_commit(
            self.d, 'notebook_name_input', name, 'enter notebook name',
            previous=previous if previous != name else None)
        h.required_touch(self.d, key('notebook_save'), 'save notebook name')
        self.d.wait(0.6)

    # ----- settings ---------------------------------------------------------
    def settings_open_row(self, row_label):
        self.d.touch(text(row_label))
        self.d.wait(0.4)

    def settings_scroll_to(self, row_key):
        """Scroll the Settings list until the row with the given key suffix is visible.

        The SettingsPage renders rows keyed 'settings_row_<key>'. This method
        drags up until the keyed row is found in the layout dump.
        """
        target_key = 'settings_row_' + row_key
        for _ in range(12):
            if h.exists(self.d, key(target_key), timeout=0):
                bounds = h.component_bounds(self.d, target_key)
                # ArkUI exposes rows as soon as a few pixels enter the clipped
                # Scroll viewport.  Move a partially exposed row into the
                # viewport before touching it; otherwise UiDriver targets its
                # off-screen centre and silently leaves Settings unchanged.
                if bounds is not None and (bounds[1] < 360 or bounds[3] > 2640):
                    if bounds[3] > 2640:
                        self.d.drag((654, 2160), (654, 1120))
                    else:
                        self.d.drag((654, 900), (654, 1800))
                    self.d.wait(0.25)
                return h.exists(self.d, key(target_key), timeout=1)
            # A deterministic physical drag advances far enough for late rows
            # (date/time/move-checked) and avoids device-specific swipe units.
            self.d.drag((654, 2160), (654, 1120))
            self.d.wait(0.25)
        return h.exists(self.d, key(target_key), timeout=1)

    def go_sync_settings(self):
        if not self.settings_scroll_to('sync_settings'):
            raise AssertionError('LOCATOR_OR_SYNC_FAILURE: sync settings row was not reachable by scrolling')
        self.d.touch(key('settings_row_sync_settings'))
        self.d.wait(0.5)

    # PLACEHOLDER_PAGES_NAV
