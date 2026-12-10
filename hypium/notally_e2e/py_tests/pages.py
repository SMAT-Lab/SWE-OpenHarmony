# -*- coding: utf-8 -*-
"""Page navigation helpers for Notally Hypium tests.

All selectors are grounded on Android captures/specs at authoring time. Phase 3
may re-ground these helpers against the real Harmony dump before executing.
"""
import os
import re
import shlex

try:
    from . import labels as L
    from .failure_classification import InfrastructureError, LocatorOrSyncError, ShellContractBrokenError
except ImportError:
    import labels as L
    from failure_classification import InfrastructureError, LocatorOrSyncError, ShellContractBrokenError

BUNDLE_NAME = os.environ.get("NOTALLY_BUNDLE", L.BUNDLE_NAME)
ABILITY_NAME = os.environ.get("NOTALLY_ABILITY", L.ABILITY_NAME)
_INPUT_CENTERS = {}


def text(value):
    from hypium import BY
    return BY.text(value)


def key(value):
    from hypium import BY
    return BY.key(value)


def drawer_key(label):
    mapping = {
        L.DRAWER_NOTES: "drawer_row_notes",
        L.DRAWER_LABELS: "drawer_row_labels",
        L.DRAWER_DELETED: "drawer_row_deleted",
        L.DRAWER_ARCHIVED: "drawer_row_archived",
        L.DRAWER_SETTINGS: "drawer_row_settings",
    }
    return mapping.get(label)


def selectors_for_label(label):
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
    row_key = drawer_key(label)
    if row_key:
        selectors.append(key(row_key))
    return selectors + keyed.get(label, [])


def tap_selectors_for_label(label):
    selectors = [text(label)]
    row_key = drawer_key(label)
    if row_key:
        selectors.append(key(row_key))
    keyed = {
        L.ACTION_TAKE_NOTE: [key("take_note_fab")],
        L.ACTION_MAKE_LIST: [key("make_list_fab")],
        L.ACTION_SEARCH: [key("toolbar_search")],
        L.ACTION_MORE_OPTIONS: [key("action_more"), key("editor_more")],
        L.ACTION_PIN: [key("action_pin"), key("editor_pin")],
        L.ACTION_ADD_LABEL: [key("toolbar_add_label")],
        L.ACTION_SAVE: [key("label_save"), key("editor_back_save")],
    }
    return selectors + keyed.get(label, [])


def input_selectors_for_label(label):
    keyed = {
        L.EDITOR_TITLE: [key("editor_title")],
        L.EDITOR_BODY: [key("editor_note_body")],
        L.CHECKLIST_ITEM: [key("list_item_input")],
        L.SEARCH_QUERY: [key("search_input")],
    }
    selectors = list(keyed.get(label, []))
    selectors.append(text(label))
    return selectors


class Pages:
    def __init__(self, driver):
        self.d = driver

    def _component_text(self, comp):
        try:
            reader = comp.getText if hasattr(comp, "getText") else comp.get_text
            return reader() or ""
        except Exception as exc:
            raise LocatorOrSyncError(
                "component text read failed: %r" % (exc,)
            ) from exc

    def _shell_output_has_error(self, lowered):
        return (
            re.search(r'\b(?:error|fail(?:ed)?|invalid|unknown option|no such option)\b', lowered)
            and not re.search(r'\b(?:0\s+errors?|no\s+errors?)\b', lowered)
        )

    def _clear_app_data(self):
        command = "bm clean -n %s -d" % BUNDLE_NAME
        try:
            result = self.d.shell(command)
        except Exception as exc:
            raise InfrastructureError(
                "device shell failed for %s: %r" % (command, exc)
            ) from exc
        output = result if isinstance(result, str) else getattr(result, "output", "")
        lowered = str(output).lower()
        if self._shell_output_has_error(lowered):
            if "unknown option" in lowered or "no such option" in lowered:
                self._shell_required("bm clean -n %s" % BUNDLE_NAME)
                return
            raise InfrastructureError(
                "device shell failed for %s: %s" % (command, str(output)[:240])
            )

    def _shell_required(self, command):
        try:
            result = self.d.shell(command)
        except Exception as exc:
            raise InfrastructureError(
                "device shell failed for %s: %r" % (command, exc)
            ) from exc
        output = result if isinstance(result, str) else getattr(result, "output", "")
        lowered = str(output).lower()
        if self._shell_output_has_error(lowered):
            raise InfrastructureError(
                "device shell failed for %s: %s" % (command, str(output)[:240])
            )
        return result

    def force_stop(self):
        self._shell_required("aa force-stop %s" % BUNDLE_NAME)

    def launch_clean(self, params=None):
        self.force_stop()
        cmd = "aa start -b %s -a %s" % (BUNDLE_NAME, ABILITY_NAME)
        for k, v in (params or {}).items():
            cmd += " --ps %s %s" % (k, v)
        self._shell_required(cmd)
        self.wait(1.2)

    def launch_fresh_install(self):
        """Clear app data with the public bundle manager, then use default entry."""
        self.force_stop()
        self._clear_app_data()
        self._shell_required("aa start -b %s -a %s" % (BUNDLE_NAME, ABILITY_NAME))
        self.wait(1.2)

    def relaunch_existing(self):
        # Allow ArkUI PersistentStorage to flush the latest AppStorage value
        # before the canonical force-stop/relaunch persistence check.
        self.wait(1.0)
        self.force_stop()
        self._shell_required("aa start -b %s -a %s" % (BUNDLE_NAME, ABILITY_NAME))
        self.wait(1.2)

    def wait(self, seconds=0.4):
        if hasattr(self.d, "wait"):
            self.d.wait(seconds)

    def exists_selector(self, selector):
        try:
            return self.d.find_component(selector) is not None
        except Exception as exc:
            raise LocatorOrSyncError(f'component lookup failed: {exc!r}') from exc

    def wait_for_selector(self, selector, timeout=2):
        try:
            comp = self.d.wait_for_component(selector, timeout=timeout)
        except TypeError:
            try:
                comp = self.d.wait_for_component(selector, timeout)
            except Exception as exc:
                raise LocatorOrSyncError(
                    "component wait failed for %r: %r" % (selector, exc)
                ) from exc
        except Exception as exc:
            raise LocatorOrSyncError(
                "component wait failed for %r: %r" % (selector, exc)
            ) from exc
        if comp is None:
            raise LocatorOrSyncError("selector did not appear: %r" % selector)
        # Preserve bounds of keyed editors before focusing replaces their
        # accessibility nodes. Callers commonly wait for both fields first.
        match = re.search(r"key\(['\"]([^'\"]+)['\"]\)", repr(selector))
        if match:
            try:
                bounds = comp.getBounds()
                _INPUT_CENTERS[match.group(1)] = (
                    (bounds.left + bounds.right) // 2,
                    (bounds.top + bounds.bottom) // 2,
                )
            except Exception:
                pass
        return comp

    def bounds_for_text(self, label, timeout=2):
        comp = self.wait_for_selector(text(label), timeout=timeout)
        try:
            return comp.getBounds()
        except Exception as exc:
            raise LocatorOrSyncError(
                "bounds failed for %s: %r" % (label, exc)
            ) from exc

    def assert_on_notes(self):
        self.wait_for_any([L.TITLE_NOTES, L.ACTION_TAKE_NOTE, L.ACTION_MAKE_LIST])

    def wait_for_any(self, labels, timeout=2):
        last = None
        for label in labels:
            for selector in selectors_for_label(label):
                try:
                    return self.wait_for_selector(selector, timeout=timeout)
                except (AssertionError, LocatorOrSyncError) as exc:
                    last = exc
        raise LocatorOrSyncError(
            "none of the expected labels appeared: %r; last=%r" % (labels, last)
        )

    def tap_label(self, label):
        for selector in tap_selectors_for_label(label):
            try:
                comp = self.d.find_component(selector)
            except Exception as exc:
                raise LocatorOrSyncError(
                    "lookup failed for %s: %r" % (label, exc)
                ) from exc
            if comp is None:
                continue
            try:
                self.d.touch(selector)
            except Exception as exc:
                raise LocatorOrSyncError(
                    "touch failed for %s: %r" % (label, exc)
                ) from exc
            self.wait()
            return
        raise AssertionError("tap target not found for %s" % label)

    def tap_key(self, value):
        selector = key(value)
        try:
            comp = self.d.find_component(selector)
        except Exception as exc:
            raise LocatorOrSyncError(
                "lookup failed for key %s: %r" % (value, exc)
            ) from exc
        # TextInput focus can leave sibling accessibility selectors present but
        # stale. Editor actions were cached before focus, so use their physical
        # bounds unconditionally instead of asking UiTest to resolve the stale
        # selector a second time.
        if value in ("editor_back_save", "add_item_button"):
            center = _INPUT_CENTERS.get(value)
            if center is None and comp is not None:
                try:
                    bounds = comp.getBounds()
                    center = ((bounds.left + bounds.right) // 2,
                              (bounds.top + bounds.bottom) // 2)
                except Exception:
                    center = None
            if center is None:
                raise LocatorOrSyncError(
                    "stable action bounds unavailable for key: %s" % value)
            try:
                self.d.touch(center)
            except Exception as exc:
                raise LocatorOrSyncError(
                    "coordinate action failed for %s: %r" % (value, exc)
                ) from exc
            self.wait()
            return
        if comp is None:
            raise AssertionError("tap target not found for key: %s" % value)
        try:
            self.d.touch(selector)
        except Exception as exc:
            raise LocatorOrSyncError(
                "touch failed for key %s: %r" % (value, exc)
            ) from exc
        self.wait()

    def tap_required_key(self, value):
        try:
            self.tap_key(value)
        except AssertionError as exc:
            raise ShellContractBrokenError(
                "required public action not found for key: %s" % value
            ) from exc

    def long_press_key(self, value):
        selector = key(value)
        try:
            comp = self.d.find_component(selector)
        except Exception as exc:
            raise LocatorOrSyncError(
                "lookup failed for long-press key %s: %r" % (value, exc)
            ) from exc
        if comp is None:
            raise AssertionError("long-press target not found for key: %s" % value)
        try:
            self.d.long_click(selector)
        except Exception as exc:
            raise LocatorOrSyncError(
                "long press failed for key %s: %r" % (value, exc)
            ) from exc
        self.wait()

    def long_press_label(self, label):
        selector = text(label)
        try:
            comp = self.d.find_component(selector)
        except Exception as exc:
            raise LocatorOrSyncError(
                "lookup failed for long press %s: %r" % (label, exc)
            ) from exc
        if comp is None:
            raise AssertionError("long-press target not found: %s" % label)
        try:
            self.d.long_click(selector)
        except Exception as exc:
            raise LocatorOrSyncError(
                "long press failed for %s: %r" % (label, exc)
            ) from exc
        self.wait()

    def drag_between_labels(self, source_label, target_label):
        try:
            source = self.d.find_component(text(source_label))
            target = self.d.find_component(text(target_label))
        except Exception as exc:
            raise LocatorOrSyncError(
                "drag endpoint lookup failed: %r" % (exc,)
            ) from exc
        if source is None or target is None:
            raise AssertionError(
                "drag endpoints not found: %r -> %r" % (source_label, target_label)
            )
        try:
            source_bounds = source.getBounds()
            target_bounds = target.getBounds()
            self.d.drag(
                ((source_bounds.left + source_bounds.right) // 2,
                 (source_bounds.top + source_bounds.bottom) // 2),
                ((target_bounds.left + target_bounds.right) // 2,
                 (target_bounds.top + target_bounds.bottom) // 2),
            )
        except Exception as exc:
            raise LocatorOrSyncError(
                "drag failed: %r -> %r: %r" %
                (source_label, target_label, exc)
            ) from exc
        self.wait(0.5)

    def drag_between_keys(self, source_key, target_key):
        try:
            source = self.d.find_component(key(source_key))
            target = self.d.find_component(key(target_key))
        except Exception as exc:
            raise LocatorOrSyncError(
                "drag handle lookup failed: %r" % (exc,)
            ) from exc
        if source is None or target is None:
            raise ShellContractBrokenError(
                "public drag handles not found: %r -> %r" %
                (source_key, target_key)
            )
        try:
            source_bounds = source.getBounds()
            target_bounds = target.getBounds()
            self.d.drag(
                ((source_bounds.left + source_bounds.right) // 2,
                 (source_bounds.top + source_bounds.bottom) // 2),
                ((target_bounds.left + target_bounds.right) // 2,
                 (target_bounds.top + target_bounds.bottom) // 2),
            )
        except Exception as exc:
            raise LocatorOrSyncError(
                "drag handle action failed: %r -> %r: %r" %
                (source_key, target_key, exc)
            ) from exc
        self.wait(0.5)

    def drag_label_left(self, label, distance=250):
        try:
            comp = self.d.find_component(text(label))
        except Exception as exc:
            raise LocatorOrSyncError(
                "drag source lookup failed for %s: %r" % (label, exc)
            ) from exc
        if comp is None:
            raise AssertionError("drag source not found: %s" % label)
        try:
            bounds = comp.getBounds()
            y = (bounds.top + bounds.bottom) // 2
            self.d.drag(
                ((bounds.left + bounds.right) // 2, y),
                (max(5, bounds.left - distance), y),
            )
        except Exception as exc:
            raise LocatorOrSyncError(
                "left drag failed for %s: %r" % (label, exc)
            ) from exc
        self.wait(0.5)

    def input_key(self, value, text_value, clear=False):
        selector = key(value)
        # Capture editor actions before focusing any TextInput can remove sibling
        # accessibility nodes. These coordinates remain stable in the fixed
        # checklist editor layout.
        stable_keys = ["editor_back_save"]
        if value == "editor_title":
            stable_keys.extend(["list_item_input", "add_item_button"])
        for stable_key in stable_keys:
            try:
                stable_comp = self.d.find_component(key(stable_key))
                if stable_comp is not None:
                    stable_bounds = stable_comp.getBounds()
                    _INPUT_CENTERS[stable_key] = (
                        (stable_bounds.left + stable_bounds.right) // 2,
                        (stable_bounds.top + stable_bounds.bottom) // 2,
                    )
            except Exception:
                pass
        try:
            comp = self.d.find_component(selector)
        except Exception as exc:
            raise LocatorOrSyncError(
                "input lookup failed for key %s: %r" % (value, exc)
            ) from exc
        if comp is None:
            center = _INPUT_CENTERS.get(value)
            if center is None:
                raise LocatorOrSyncError(
                    "input target not found for key: %s" % value)
        else:
            # ArkUI replaces these keyed TextInput accessibility nodes when
            # focus or onChange changes editor state. Keep only the bounds from
            # the original node and let Hypium input at that stable coordinate.
            bounds = comp.getBounds()
            center = ((bounds.left + bounds.right) // 2,
                      (bounds.top + bounds.bottom) // 2)
            _INPUT_CENTERS[value] = center
        try:
            # Focus the field before using the IME. UiComponent.clearText may
            # replace ArkUI accessibility nodes, so replacement edits continue
            # against the focused coordinate rather than the old object.
            if clear and comp is not None:
                try:
                    comp.clearText()
                except Exception:
                    pass
            try:
                self.d.touch(center)
            except Exception as exc:
                raise LocatorOrSyncError(
                    "input focus touch failed for key %s: %r" %
                    (value, exc)
                ) from exc
            self.wait(0.2)
            command = "uitest uiInput inputText %d %d %s" % (
                center[0], center[1], shlex.quote(text_value))
            result = self.d.shell(command)
            if isinstance(result, str):
                lowered = result.lower().strip()
                if (("error" in lowered and "no error" not in lowered) or
                        "failed" in lowered or "failure" in lowered):
                    raise LocatorOrSyncError(
                        "text input command failed for key %s: %s" %
                        (value, result[:240])
                    )
            self.wait(0.8)
            # Close only the title IME before moving to the lower item field.
            # Keep checklist item editors focused: their public Enter/Next action
            # is required when sibling accessibility nodes disappear.
            if value == "editor_title":
                self.d.shell("uitest uiInput keyEvent Back")
                self.wait(0.8)
            elif value.endswith("_edit_input"):
                # Leave replacement text focused; editor save commits the latest
                # visible draft. Sending Enter here can race ArkUI's onChange.
                self.wait(0.8)
            refreshed = self.d.find_component(selector)
            if refreshed is not None:
                actual = self._component_text(refreshed)
                if actual != text_value:
                    raise LocatorOrSyncError(
                        "text input did not stick for key %s: expected=%r actual=%r" %
                        (value, text_value, actual)
                    )
        except LocatorOrSyncError:
            raise
        except Exception as exc:
            raise LocatorOrSyncError(
                "text input failed for key %s: %r" % (value, exc)
            ) from exc
        self.wait(0.4)

    def text_for_key(self, value):
        selector = key(value)
        try:
            comp = self.d.find_component(selector)
        except Exception as exc:
            raise LocatorOrSyncError(
                "text lookup failed for key %s: %r" % (value, exc)
            ) from exc
        if comp is None:
            raise AssertionError("text target not found for key: %s" % value)
        try:
            return self._component_text(comp)
        except Exception as exc:
            raise LocatorOrSyncError(
                "text read failed for key %s: %r" % (value, exc)
            ) from exc

    def tap_key_edge(self, value, right_edge):
        selector = key(value)
        try:
            comp = self.d.find_component(selector)
        except Exception as exc:
            raise LocatorOrSyncError(
                "edge target lookup failed for key %s: %r" % (value, exc)
            ) from exc
        if comp is None:
            raise AssertionError("edge target not found for key: %s" % value)
        try:
            bounds = comp.getBounds()
            x = bounds.right - 2 if right_edge else bounds.left + 2
            self.d.click(x, (bounds.top + bounds.bottom) // 2)
        except Exception as exc:
            raise LocatorOrSyncError(
                "edge click failed for key %s: %r" % (value, exc)
            ) from exc
        self.wait(0.5)

    def send_key_event(self, event_name):
        try:
            # The checklist draft's public Next action is equivalent to Add Item.
            # A coordinate tap is stable even when the focused TextInput hides
            # sibling accessibility nodes, and avoids IME-specific Enter mapping.
            if event_name == "Enter" and "add_item_button" in _INPUT_CENTERS:
                self.d.touch(_INPUT_CENTERS["add_item_button"])
                result = ""
            else:
                result = self.d.shell("uitest uiInput keyEvent %s" % event_name)
        except Exception as exc:
            raise InfrastructureError(
                "key event %s failed: %r" % (event_name, exc)
            ) from exc
        if isinstance(result, str) and ("error" in result.lower() or "fail" in result.lower()):
            raise InfrastructureError(
                "key event %s failed: %s" % (event_name, result[:240])
            )
        self.wait(0.4)

    def go_back(self):
        try:
            if hasattr(self.d, "go_back"):
                self.d.go_back()
            else:
                self.d.shell("uitest uiInput keyEvent Back")
        except Exception as exc:
            raise LocatorOrSyncError("back navigation failed: %r" % (exc,)) from exc
        self.wait()

    def required_go_back(self):
        self.go_back()

    def open_drawer(self):
        if self.exists_selector(key("drawer_overlay")):
            return
        try:
            self.tap_key("toolbar_nav")
        except AssertionError:
            self.tap_label("Open navigation drawer")
        self.wait()
        if self.exists_selector(key("drawer_overlay")):
            return
        # Label-picker/action-mode exits can consume the first navigation tap while
        # returning to Notes. Reacquire the fresh toolbar and perform the drawer
        # action once, rather than waiting on the stale transition.
        if self.exists_selector(key("toolbar_nav")):
            self.tap_key("toolbar_nav")
        self.wait_for_selector(key("drawer_overlay"), timeout=4)

    def tap_drawer_row(self, row_label):
        row_key = drawer_key(row_label)
        if not row_key:
            raise AssertionError("no drawer key for row: %s" % row_label)
        try:
            self.tap_key(row_key)
        except AssertionError:
            self.open_drawer()
            self.tap_key(row_key)

    def drawer_to(self, row_label):
        self.open_drawer()
        self.tap_drawer_row(row_label)

    def open_notes(self):
        self.drawer_to(L.DRAWER_NOTES)
        self.wait_for_any([L.TITLE_NOTES, L.ACTION_TAKE_NOTE, L.ACTION_MAKE_LIST])

    def open_labels(self):
        self.drawer_to(L.DRAWER_LABELS)
        self.wait_for_any([L.TITLE_LABELS, L.ACTION_ADD_LABEL])

    def open_deleted(self):
        self.drawer_to(L.DRAWER_DELETED)
        self.wait_for_any([L.TITLE_DELETED])

    def open_archived(self):
        self.drawer_to(L.DRAWER_ARCHIVED)
        self.wait_for_any([L.TITLE_ARCHIVED])

    def open_settings(self):
        self.drawer_to(L.DRAWER_SETTINGS)
        self.wait_for_any([L.TITLE_SETTINGS, L.SET_VIEW, L.SET_THEME])

    def open_search(self):
        if self.exists_selector(key("search_input")):
            return
        try:
            self.tap_key("toolbar_search")
        except AssertionError:
            self.tap_label(L.ACTION_SEARCH)
        self.wait_for_selector(key("search_input"), timeout=5)

    def in_text_editor(self):
        return self.exists_selector(key("editor_note_body")) or self.exists_selector(key("editor_title"))

    def in_list_editor(self):
        return self.exists_selector(key("list_item_input")) or self.exists_selector(key("add_item_button"))

    def open_text_editor(self):
        try:
            self.tap_key("take_note_fab")
        except AssertionError:
            self.tap_label(L.ACTION_TAKE_NOTE)
        self.wait_for_any([L.EDITOR_TITLE, L.EDITOR_BODY])

    def open_list_editor(self):
        try:
            self.tap_key("make_list_fab")
        except AssertionError:
            self.tap_label(L.ACTION_MAKE_LIST)
        self.wait_for_any([L.EDITOR_TITLE, L.CHECKLIST_ITEM, L.CHECKLIST_ADD_ITEM])

    def enter_text(self, label, value):
        for selector in input_selectors_for_label(label):
            try:
                candidate = self.d.find_component(selector)
            except Exception as exc:
                raise LocatorOrSyncError(
                    "input lookup failed for %s: %r" % (label, exc)
                ) from exc
            if candidate is None:
                continue
            selector_key = getattr(selector, "value", "")
            if selector_key and "key=" in selector_key:
                try:
                    key_name = selector_key.split("key=", 1)[1].rstrip(")'\"")
                    self.input_key(key_name, value, clear=True)
                    return
                except Exception:
                    pass
            try:
                if hasattr(candidate, "input_text"):
                    candidate.input_text(value)
                else:
                    candidate.inputText(value)
                self.wait()
                return
            except Exception as exc:
                raise LocatorOrSyncError(
                    "text input failed for %s: %r" % (label, exc)
                ) from exc
        raise AssertionError("input target not found for %s" % label)

    def perform_operation(self, operation, targets):
        lower = operation.lower()
        if "toolbar navigation" in lower:
            self.tap_key("toolbar_nav")
            return
        if "notes row" in lower:
            self.tap_drawer_row(L.DRAWER_NOTES)
            return
        if "labels row" in lower:
            self.tap_drawer_row(L.DRAWER_LABELS)
            return
        if "deleted row" in lower:
            self.tap_drawer_row(L.DRAWER_DELETED)
            return
        if "archived row" in lower:
            self.tap_drawer_row(L.DRAWER_ARCHIVED)
            return
        if "settings row" in lower:
            self.tap_drawer_row(L.DRAWER_SETTINGS)
            return
        if "label" in lower and ("long press" in lower or "rename" in lower or "delete" in lower):
            try:
                self.long_press_key("label_row_work")
            except AssertionError:
                self.long_press_label(L.SAMPLE_LABEL)
            self.wait()
            return
        if "long press" in lower:
            try:
                self.long_press_key("note_card_alpha")
            except AssertionError:
                self.long_press_label(L.SAMPLE_TEXT_TITLE)
            self.wait()
            return
        if "selected/unselected" in lower or "note row outside" in lower or "tap note row" in lower:
            try:
                self.tap_key("note_card_alpha")
            except AssertionError:
                self.tap_label(L.SAMPLE_TEXT_TITLE)
            return
        if "close/up" in lower or "tap up" in lower:
            try:
                self.tap_key("toolbar_nav")
            except AssertionError:
                self.go_back()
            return
        if "pin" in lower:
            try:
                self.tap_key("action_pin")
            except AssertionError:
                self.tap_key("editor_pin")
            return
        if "add item" in lower:
            self.tap_key("add_item_button")
            return
        if "toggle checked" in lower:
            self.tap_key("list_item_checkbox")
            return
        if "delete item" in lower or ("drag" in lower and "item" in lower):
            raise AssertionError("NEED_DEVICE_CONFIRM: no grounded selector/action for operation: %s" % operation)
        if "edit item" in lower or "press next" in lower:
            self.enter_text(L.CHECKLIST_ITEM, L.SAMPLE_LIST_ITEM_A)
            return
        if "edit title" in lower:
            self.enter_text(L.EDITOR_TITLE, L.SAMPLE_TEXT_TITLE)
            return
        if "edit body" in lower:
            self.enter_text(L.EDITOR_BODY, L.SAMPLE_TEXT_BODY)
            return
        if "type keyword" in lower:
            if not self.exists_selector(key("search_input")):
                self.open_search()
            self.enter_text(L.SEARCH_QUERY, "Alpha")
            return
        if "choose notes" in lower:
            if not self.exists_selector(key("search_scope_notes")):
                self.open_search()
            self.tap_key("search_scope_notes")
            return
        if "choose deleted" in lower:
            if not self.exists_selector(key("search_scope_deleted")):
                self.open_search()
            self.tap_key("search_scope_deleted")
            return
        if "choose archived" in lower:
            if not self.exists_selector(key("search_scope_archived")):
                self.open_search()
            self.tap_key("search_scope_archived")
            return
        if "max title" in lower or "sliders" in lower:
            self.tap_key("slider_max_title")
            return
        if "view/theme/date format/text size" in lower:
            self.tap_key("pref_view")
            return
        if "labels" in lower and self.in_text_editor():
            self.tap_key("editor_more")
            self.tap_label(L.ACTION_LABELS)
            return
        if "labels" in lower:
            try:
                self.tap_key("action_more")
            except AssertionError:
                self.tap_key("editor_more")
            self.tap_label(L.ACTION_LABELS)
            return
        if ("search" in lower or "next/previous" in lower) and self.in_text_editor():
            raise AssertionError("NEED_DEVICE_CONFIRM: no grounded editor-search action for operation: %s" % operation)
        if "add label" in lower:
            self.tap_key("toolbar_add_label")
            self.enter_text("Name", L.SAMPLE_LABEL)
            self.tap_key("label_save")
            return
        if "delete all" in lower:
            self.tap_key("toolbar_delete_all")
            return
        if "restore" in lower or "unarchive" in lower:
            if self.in_text_editor() or self.in_list_editor():
                try:
                    self.tap_key("editor_back_save")
                except AssertionError:
                    self.go_back()
                return
            try:
                self.tap_key("toolbar_nav")
            except AssertionError:
                self.go_back()
            return
        if "archive" in lower or "delete" in lower or "copy" in lower or "color" in lower or "export" in lower:
            try:
                self.tap_key("action_more")
            except AssertionError:
                self.tap_key("editor_more")
            if "archive" in lower:
                self.tap_label(L.ACTION_ARCHIVE)
            elif "delete" in lower:
                self.tap_label(L.ACTION_DELETE)
            elif "copy" in lower:
                self.tap_label("Make a copy")
            elif "color" in lower:
                self.tap_label(L.ACTION_CHANGE_COLOR)
            else:
                self.tap_label("Export")
            return
        if lower in ["bold", "link", "italic", "monospace", "strikethrough", "clear formatting"]:
            raise AssertionError("NEED_DEVICE_CONFIRM: rich-text toolbar selector is not grounded for operation: %s" % operation)
        for target in targets:
            if not target:
                continue
            try:
                self.tap_label(target)
                return
            except AssertionError:
                pass
        if "take note" in lower:
            self.open_text_editor()
        elif "make list" in lower:
            self.open_list_editor()
        elif "search" in lower:
            self.open_search()
        elif "settings" in lower:
            self.open_settings()
        elif "label" in lower:
            self.open_labels()
        elif "deleted" in lower:
            self.open_deleted()
        elif "archived" in lower:
            self.open_archived()
        elif "back" in lower or "up" in lower:
            self.go_back()
        else:
            raise AssertionError("no grounded action target for operation: %s" % operation)
