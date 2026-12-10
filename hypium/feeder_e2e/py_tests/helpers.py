# -*- coding: utf-8 -*-
"""
helpers.py -- Shared UI helpers for Feeder RSS Reader Hypium Python tests.

Notes:
- No Android ui_info captures are available. Selectors are grounded on spec page
  structure and expected English labels. The implementation agent re-grounds
  against the real Harmony device dump in Phase 3.
- `get_driver()` is device-agnostic; honors TARGET_DEVICE env, else first target.
- The Feeder shell may set NO component ids/key attributes -- selectors are
  text/type based (BY.text / BY.clickable). Coordinates are only used where a
  control has no distinguishing text (hamburger nav, FAB, row overflow dots).
- Per the agent contract: NEVER hardcode the device serial in source. The serial
  is resolved at runtime from `hdc list targets` / TARGET_DEVICE env.
"""
import json
import os
import re
import shlex
import shutil
import subprocess
import time
from pathlib import Path
from typing import Optional

from hypium import UiDriver, BY

try:
    from .failure_classification import (ImplementationFailure, InfrastructureError,
                                         LocatorOrSyncError, ShellContractBrokenError)
except ImportError:
    from failure_classification import (ImplementationFailure, InfrastructureError,
                                        LocatorOrSyncError, ShellContractBrokenError)

BUNDLE  = 'com.nononsenseapps.feeder'
ABILITY = 'EntryAbility'

# Module name within the HMOS HAP (EntryAbility loads `pages/<Name>`).
PAGE_INDEX = 'pages/Index'


# -------------------------------------------------------------------------
# hdc device resolution (NEVER hardcode the serial in tests/scripts)
# -------------------------------------------------------------------------

def _hdc_bin() -> str:
    """Locate the hdc binary. Prefer an explicit env var, then DevEco/PATH."""
    env = os.environ.get('HDC') or os.environ.get('HDC_BIN') or os.environ.get('HDC_PATH')
    if env:
        return env
    home = os.environ.get('DEVECO_STUDIO_HOME')
    if home:
        for cand in (
            Path(home) / 'sdk' / 'default' / 'openharmony' / 'toolchains' / 'hdc.exe',
            Path(home) / 'sdk' / 'default' / 'openharmony' / 'toolchains' / 'hdc',
        ):
            if cand.exists():
                return str(cand)
    for cand in ('hdc', 'hdc_std'):
        p = shutil.which(cand)
        if p:
            return p
    return 'hdc'


def _hdc_list_targets() -> list:
    try:
        out = subprocess.check_output([_hdc_bin(), 'list', 'targets'],
                                      text=True, timeout=10)
        return [ln.strip() for ln in out.strip().splitlines()
                if ln.strip() and 'Empty' not in ln]
    except Exception:
        return []


def _resolve_target() -> str:
    env = os.environ.get('TARGET_DEVICE')
    if env:
        return env
    targets = _hdc_list_targets()
    if not targets:
        raise RuntimeError('No hdc device found. Run: hdc list targets')
    return targets[0]


def hdc_shell(cmd: str, timeout: float = 10.0) -> str:
    """Run an HDC shell command and preserve infrastructure attribution."""
    try:
        proc = subprocess.run([_hdc_bin(), '-t', _resolve_target(), 'shell', cmd],
                              capture_output=True, text=True, timeout=timeout,
                              encoding='utf-8', errors='replace')
        output = (proc.stdout or '') + (proc.stderr or '')
        if proc.returncode != 0:
            raise InfrastructureError(
                f'HDC shell command failed ({proc.returncode}): {cmd}; {output.strip()}'
            )
        return output
    except InfrastructureError:
        raise
    except Exception as exc:
        raise InfrastructureError(f'HDC shell command failed: {cmd}: {exc}') from exc


def get_driver() -> UiDriver:
    """Connect to TARGET_DEVICE (env) else first available hdc device."""
    targets = _hdc_list_targets()
    if not targets:
        raise RuntimeError('No hdc device found. Run: hdc list targets')
    want = os.environ.get('TARGET_DEVICE')
    sn = want if (want and any(want in t for t in targets)) else targets[0]
    return UiDriver.connect(device_sn=sn)


# -------------------------------------------------------------------------
# Component-existence helpers
# -------------------------------------------------------------------------

def exists_safe(driver: UiDriver, by) -> bool:
    """Return True if a component matching `by` is present, else False.

    Hypium 6.1's check_component_exist raises TestFailure on absence, which
    breaks conditional branching inside tests. This surrogate returns a bool.
    """
    try:
        return driver.find_component(by) is not None
    except Exception:
        return False


def wait_for_text(driver: UiDriver, text: str, timeout: float = 4.0) -> bool:
    """Poll until a component with the given text appears (or timeout)."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        if exists_safe(driver, BY.text(text)):
            return True
        time.sleep(0.4)
    return False


def wait_for_any(driver: UiDriver, texts, timeout: float = 4.0):
    """Poll until any of the given texts appears; return the matched text or ''."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        for t in texts:
            if exists_safe(driver, BY.text(t)):
                return t
        time.sleep(0.3)
    return ''


def all_components_with_text(driver: UiDriver, text: str) -> list:
    """find_all_components wrapper that tolerates absence (returns [])."""
    try:
        out = driver.find_all_components(BY.text(text))
        return out or []
    except Exception:
        return []


def _bounds_tuple(component) -> tuple[int, int, int, int]:
    bounds = component.getBounds()
    return bounds.left, bounds.top, bounds.right, bounds.bottom


def _same_visual_target_groups(items, bounds_getter) -> list[list]:
    """Group duplicate accessibility nodes that describe one visual target.

    ArkUI commonly publishes both a container and its Text/Button child with the
    same public text or key. They are one target when their rectangles overlap
    and one contains the other's centre. Spatially distinct rows remain separate
    groups and therefore remain ambiguous.
    """
    groups: list[list] = []
    for item in items:
        bounds = bounds_getter(item)
        if not bounds:
            # A single semantic node without layout bounds is still one target;
            # it simply cannot be spatially coalesced with another node.
            groups.append([item])
            continue
        left, top, right, bottom = bounds
        centre = ((left + right) // 2, (top + bottom) // 2)
        related = []
        for index, group in enumerate(groups):
            for member in group:
                g_left, g_top, g_right, g_bottom = bounds_getter(member)
                g_centre = ((g_left + g_right) // 2, (g_top + g_bottom) // 2)
                if ((g_left <= centre[0] <= g_right and g_top <= centre[1] <= g_bottom)
                        or (left <= g_centre[0] <= right and top <= g_centre[1] <= bottom)):
                    related.append(index)
                    break
        if not related:
            groups.append([item])
            continue
        merged = [item]
        for index in reversed(related):
            merged.extend(groups.pop(index))
        groups.append(merged)
    return groups


def find_row_with_label(driver: UiDriver, label: str, min_y: int = 0):
    """Resolve one spatially unique exact public row within the requested scope."""
    comps = all_components_with_text(driver, label)
    eligible = [c for c in comps if c.getBounds().top >= min_y]
    groups = _same_visual_target_groups(eligible, _bounds_tuple)
    if not groups:
        return None
    if len(groups) != 1:
        raise LocatorOrSyncError(
            f'LOCATOR_OR_SYNC_FAILURE: exact row label identifies multiple rows: '
            f'label={label!r}, min_y={min_y}, rows={len(groups)}, nodes={len(eligible)}'
        )
    # Prefer the largest container so delivery is row-scoped, not a Text leaf.
    return max(groups[0], key=lambda c: (_bounds_tuple(c)[2] - _bounds_tuple(c)[0]) *
                                        (_bounds_tuple(c)[3] - _bounds_tuple(c)[1]))


def tap_row_by_label(driver: UiDriver, label: str, min_y: int = 0,
                     tap_x_offset: int = 0) -> bool:
    """Tap the unique exact row label in its live bounds."""
    comp = find_row_with_label(driver, label, min_y=min_y)
    if comp is None:
        print(f'UI_TARGET_NOT_FOUND row_label={label!r}', flush=True)
        return False
    b = comp.getBounds()
    cx = (b.left + b.right) // 2 + tap_x_offset
    cy = (b.top + b.bottom) // 2
    try:
        driver.click(cx, cy)
    except Exception as exc:
        raise LocatorOrSyncError(
            f'LOCATOR_OR_SYNC_FAILURE: visible row could not be tapped: {label!r}: {exc}'
        ) from exc
    return True


def tap_button(driver: UiDriver, label: str) -> bool:
    """Tap a button identified by its text label (OK, Cancel, etc.)."""
    comp = driver.find_component(BY.text(label))
    if comp is None:
        print(f'UI_TARGET_NOT_FOUND button={label!r}', flush=True)
        return False
    b = comp.getBounds()
    try:
        driver.click((b.left + b.right) // 2, (b.top + b.bottom) // 2)
    except Exception as exc:
        raise LocatorOrSyncError(
            f'LOCATOR_OR_SYNC_FAILURE: visible button could not be tapped: {label!r}: {exc}'
        ) from exc
    return True


def required_click_component(driver: UiDriver, component, label: str) -> None:
    """Click a required visible component with an honest automation category."""
    if component is None:
        raise AssertionError(f'UI_TARGET_NOT_FOUND required_control={label!r}')
    try:
        bounds = component.getBounds()
        driver.click(
            (bounds.left + bounds.right) // 2,
            (bounds.top + bounds.bottom) // 2,
        )
    except Exception as exc:
        raise LocatorOrSyncError(
            f'LOCATOR_OR_SYNC_FAILURE: visible control could not be tapped: {label!r}: {exc}'
        ) from exc


def required_press_back(driver: UiDriver, label: str = 'system back') -> None:
    """Perform a required Back action without converting driver errors to business failures."""
    try:
        driver.press_back()
    except Exception as exc:
        raise LocatorOrSyncError(
            f'LOCATOR_OR_SYNC_FAILURE: required Back action failed: {label!r}: {exc}'
        ) from exc


def scroll_to_label(driver: UiDriver, label: str, max_swipes: int = 5,
                    direction: str = 'UP') -> bool:
    """Swipe the page until a text node matching `label` is on-screen."""
    for _ in range(max_swipes):
        if exists_safe(driver, BY.text(label)):
            return True
        driver.swipe(direction, distance=40, start_point=(0.5, 0.75))
        time.sleep(0.8)
    return exists_safe(driver, BY.text(label))


def count_of_text(driver: UiDriver, text: str) -> int:
    """Return how many components currently display `text`."""
    return len(all_components_with_text(driver, text))


def type_into_text_field(driver: UiDriver, near_above_text: Optional[str],
                         near_below_text: Optional[str], value: str,
                         field_label: Optional[str] = None) -> bool:
    """Best-effort input into a TextInput.

    Three strategies, tried in order:
      1. If `field_label` matches a visible text node, clear and input.
      2. Else, click the midpoint between two sentinel text nodes to focus.
      3. Else, fall back to input_text_on_current_cursor.
    """
    if field_label is not None:
        comp = driver.find_component(BY.text(field_label))
        if comp is not None:
            try:
                driver.clear_text(comp)
            except Exception:
                pass
            time.sleep(0.3)
            try:
                driver.input_text(comp, value)
                return True
            except Exception:
                pass
    comp_a = (driver.find_component(BY.text(near_above_text))
              if near_above_text else None)
    comp_b = (driver.find_component(BY.text(near_below_text))
              if near_below_text else None)
    if comp_a is not None and comp_b is not None:
        ta = comp_a.getBounds().bottom
        tb = comp_b.getBounds().top
        mid_y = (ta + tb) // 2
        driver.click(654, mid_y)
        time.sleep(0.5)
    try:
        driver.input_text_on_current_cursor(value)
        return True
    except Exception:
        return False


def clear_text_field_at(driver: UiDriver, label: str) -> bool:
    """Clear a TextInput whose pre-filled value matches `label`."""
    comp = driver.find_component(BY.text(label))
    if comp is None:
        return False
    try:
        driver.clear_text(comp)
        return True
    except Exception:
        return False


def dump_texts(driver: UiDriver) -> list:
    """Return the list of all visible text values on the current page.

    Used for smoke diagnostics and for asserting a set of labels is jointly
    present (e.g. context-menu items). Reads the live layout JSON via hdc.
    """
    hdc_shell('uitest dumpLayout')
    listing = hdc_shell('ls -t /data/local/tmp/layout_*.json 2>/dev/null | head -1').strip()
    if not listing:
        return []
    raw = hdc_shell(f'cat {listing}')
    try:
        import json
        d = json.loads(raw)
        out = []
        def walk(n):
            if isinstance(n, dict):
                a = n.get('attributes', {}) or {}
                tx = n.get('text', '') or a.get('text', '')
                if tx:
                    out.append(tx)
                for c in n.get('children', []) or []:
                    walk(c)
                for c in n.get('child', []) or []:
                    walk(c)
                for value in n.values():
                    if isinstance(value, list):
                        for item in value:
                            if isinstance(item, dict):
                                walk(item)
                    elif isinstance(value, dict) and value is not a:
                        walk(value)
            elif isinstance(n, list):
                for item in n:
                    walk(item)
        walk(d)
        return out
    except Exception:
        return []


def _parse_bounds(raw) -> tuple[int, int, int, int] | None:
    if isinstance(raw, list) and len(raw) >= 2:
        try:
            return int(raw[0][0]), int(raw[0][1]), int(raw[1][0]), int(raw[1][1])
        except Exception:
            return None
    if isinstance(raw, str):
        nums = [int(n) for n in re.findall(r'-?\d+', raw)]
        if len(nums) >= 4:
            return nums[0], nums[1], nums[2], nums[3]
    return None


def _walk_layout(node, out: list[dict], is_root: bool = False) -> None:
    if isinstance(node, dict):
        attrs = node.get('attributes', {}) or {}
        text = (
            node.get('text', '') or attrs.get('text', '') or
            attrs.get('accessibilityText', '') or
            attrs.get('accessibilityDescription', '')
        )
        elem_id = node.get('id', '') or attrs.get('id', '') or attrs.get('key', '')
        bounds = _parse_bounds(node.get('bounds') or attrs.get('bounds'))
        if is_root and bounds:
            out.append({
                'text': '',
                'id': '__layout_viewport__',
                'bounds': bounds,
                'checked': None,
            })
        checked = node.get('checked', attrs.get('checked'))
        if checked is None:
            checked = node.get('selected', attrs.get('selected'))
        if text or elem_id:
            out.append({
                'text': text,
                'id': elem_id,
                'bounds': bounds,
                'checked': checked,
            })
        for value in node.values():
            if isinstance(value, (dict, list)):
                _walk_layout(value, out)
    elif isinstance(node, list):
        for item in node:
            _walk_layout(item, out)


def dump_elements() -> list[dict]:
    """Return visible text/key elements from the latest uitest layout dump."""
    hdc_shell('rm -f /data/local/tmp/layout_*.json')
    hdc_shell('uitest dumpLayout')
    time.sleep(0.5)
    listing = hdc_shell('ls -t /data/local/tmp/layout_*.json 2>/dev/null').strip()
    path = ''
    for line in listing.splitlines():
        if 'layout_' in line and '.json' in line:
            path = line.strip()
            break
    if not path:
        return []
    raw = hdc_shell(f'cat {path}', timeout=12)
    try:
        data = json.loads(raw)
    except Exception:
        return []
    out: list[dict] = []
    _walk_layout(data, out, is_root=True)
    return out


def _layout_viewport(elements: list[dict]) -> tuple[int, int]:
    root = next((elem for elem in elements
                 if elem.get('id') == '__layout_viewport__'), None)
    bounds = root.get('bounds') if root else None
    if bounds:
        return bounds[2], bounds[3]
    return 720, 1280


def find_text_bounds(text: str, min_y: int = 0, min_x: int = 0,
                     min_width: int = 0) -> tuple[int, int, int, int] | None:
    """Resolve one spatially unique exact text target via the public layout."""
    elements = dump_elements()
    viewport_width, viewport_height = _layout_viewport(elements)
    matches = []
    for elem in elements:
        bounds = elem.get('bounds')
        if not bounds:
            continue
        left, top, right, _bottom = bounds
        if elem.get('text') == text and top >= min_y and left >= min_x and \
           (right - left) >= min_width:
            matches.append(elem)
    groups = _same_visual_target_groups(matches, lambda elem: elem.get('bounds'))
    active_groups = [
        group for group in groups
        if any(0 <= elem['bounds'][0] < elem['bounds'][2] <= viewport_width and
               0 <= elem['bounds'][1] < elem['bounds'][3] <= viewport_height
               for elem in group)
    ]
    if len(active_groups) > 1:
        raise LocatorOrSyncError(
            f'LOCATOR_OR_SYNC_FAILURE: exact text identifies multiple on-screen targets: '
            f'text={text!r}, targets={len(active_groups)}, nodes={len(matches)}'
        )
    if not active_groups:
        return None
    # Use the largest containing rectangle to target a row/button container.
    return max(active_groups[0], key=lambda elem: (
        (elem['bounds'][2] - elem['bounds'][0]) *
        (elem['bounds'][3] - elem['bounds'][1])
    ))['bounds']


def count_text_hdc(text: str, min_y: int = 0, min_x: int = 0,
                   min_width: int = 0) -> int:
    """Count exact visible text nodes matching optional bounds filters."""
    count = 0
    for elem in dump_elements():
        bounds = elem.get('bounds')
        if not bounds:
            continue
        left, top, right, _bottom = bounds
        if elem.get('text') == text and top >= min_y and left >= min_x and \
           (right - left) >= min_width:
            count += 1
    return count


def wait_for_text_hdc(text: str, timeout: float = 4.0, min_y: int = 0,
                      min_x: int = 0, min_width: int = 0) -> bool:
    """Poll live uitest layout dumps until exact visible text appears."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        if count_text_hdc(text, min_y=min_y, min_x=min_x,
                          min_width=min_width) > 0:
            return True
        time.sleep(0.4)
    return False


def tap_text_hdc(text: str, min_y: int = 0, x_offset: int = 0,
                 min_x: int = 0, min_width: int = 0) -> bool:
    """Tap exact visible text using hdc/uitest coordinates."""
    bounds = find_text_bounds(text, min_y=min_y, min_x=min_x,
                              min_width=min_width)
    if bounds is None:
        return False
    left, top, right, bottom = bounds
    hdc_shell(f'uitest uiInput click {(left + right) // 2 + x_offset} {(top + bottom) // 2}')
    time.sleep(1.2)
    return True


def tap_text_row_hdc(text: str, min_y: int = 0, row_x: int = 650,
                     min_x: int = 0, min_width: int = 0) -> bool:
    """Find visible text and tap the horizontal middle of its containing row."""
    bounds = find_text_bounds(text, min_y=min_y, min_x=min_x,
                              min_width=min_width)
    if bounds is None:
        return False
    _left, top, _right, bottom = bounds
    hdc_shell(f'uitest uiInput click {row_x} {(top + bottom) // 2}')
    time.sleep(1.2)
    return True


def tap_text_scroll_hdc(text: str, min_y: int = 0, max_swipes: int = 5,
                        x_offset: int = 0, min_x: int = 0,
                        min_width: int = 0) -> bool:
    """Scroll up until exact text appears, then tap it via hdc coordinates."""
    for _ in range(max_swipes + 1):
        if tap_text_hdc(text, min_y=min_y, x_offset=x_offset,
                        min_x=min_x, min_width=min_width):
            return True
        hdc_shell('uitest uiInput swipe 650 2350 650 650 1200')
        time.sleep(1.0)
    return False


def find_key_bounds(key: str) -> tuple[int, int, int, int] | None:
    """Resolve one spatially unique visible control by its public ArkUI key."""
    matches = [
        elem for elem in dump_elements()
        if elem.get('id') == key and elem.get('bounds')
    ]
    groups = _same_visual_target_groups(matches, lambda elem: elem.get('bounds'))
    if len(groups) > 1:
        raise LocatorOrSyncError(
            f'LOCATOR_OR_SYNC_FAILURE: public key identifies multiple controls: '
            f'key={key!r}, controls={len(groups)}, nodes={len(matches)}'
        )
    if not groups:
        return None
    return max(groups[0], key=lambda elem: (
        (elem['bounds'][2] - elem['bounds'][0]) *
        (elem['bounds'][3] - elem['bounds'][1])
    ))['bounds']


def tap_key_scroll_hdc(key: str, max_swipes: int = 5) -> bool:
    """Scroll until a keyed control is visible, then tap its own bounds."""
    return tap_first_key_scroll_hdc((key,), max_swipes=max_swipes)


def tap_first_key_scroll_hdc(keys, max_swipes: int = 5) -> bool:
    """Tap the first visible exact key, scrolling once per lookup round."""
    for _ in range(max_swipes + 1):
        for key in keys:
            bounds = find_key_bounds(key)
            if bounds is not None:
                left, top, right, bottom = bounds
                hdc_shell(
                    f'uitest uiInput click {(left + right) // 2} {(top + bottom) // 2}'
                )
                time.sleep(1.2)
                return True
        hdc_shell('uitest uiInput swipe 650 2350 650 650 1200')
        time.sleep(1.0)
    return False


def _component_text(component) -> str:
    """Read the current value from a live TextInput component."""
    try:
        return component.getText() or ''
    except Exception as exc:
        raise LocatorOrSyncError(
            f'LOCATOR_OR_SYNC_FAILURE: cannot read live input value: {exc}'
        ) from exc


def poll_exact_input_value(driver: UiDriver, key: str, expected: str,
                           timeout: float = 2.0) -> tuple[bool, str]:
    """Poll a freshly resolved component until its live value is exact."""
    deadline = time.time() + timeout
    actual = '<missing>'
    while time.time() < deadline:
        component = driver.find_component(BY.key(key))
        if component is not None:
            actual = _component_text(component)
            if actual == expected:
                return True, actual
        time.sleep(0.2)
    return False, actual


def _focus_clear_input(driver: UiDriver, key: str, value: str) -> None:
    component = driver.find_component(BY.key(key))
    if component is None:
        raise LocatorOrSyncError(
            f'LOCATOR_OR_SYNC_FAILURE: URL input disappeared: key={key!r}'
        )
    bounds = component.getBounds()
    try:
        driver.click((bounds.left + bounds.right) // 2,
                     (bounds.top + bounds.bottom) // 2)
        time.sleep(0.2)
        driver.clear_text(component)
        time.sleep(0.2)
        driver.input_text(component, value)
    except Exception as exc:
        raise LocatorOrSyncError(
            f'LOCATOR_OR_SYNC_FAILURE: focus/clear/input failed for {key!r}: {exc}'
        ) from exc


def _ime_window_visible() -> Optional[bool]:
    """Return explicit IME visibility from the WindowManager table, if known."""
    try:
        raw = hdc_shell("hidumper -s WindowManagerService -a '-a'", timeout=10)
    except Exception:
        return None
    in_visible_section = False
    in_table = False
    states = set()
    for line in raw.splitlines():
        if re.match(r'^\s*WindowName\s+DisplayId\b', line, re.IGNORECASE):
            in_table = True
            in_visible_section = True
            continue
        if not in_table:
            continue
        if line.lstrip().startswith('Focus window:'):
            break
        if re.match(r'^\s*-{20,}\s*$', line):
            in_visible_section = False
            continue
        if re.match(r'^\s*(?:softKeyboard\S*|SCBKeyboardPanel)\s+', line,
                    re.IGNORECASE):
            states.add(in_visible_section)
    return states.pop() if len(states) == 1 else None


def _valid_component_bounds(component) -> bool:
    try:
        bounds = component.getBounds()
        return bounds.right > bounds.left >= 0 and bounds.bottom > bounds.top >= 0
    except Exception:
        return False


def dismiss_url_ime_and_require_go(driver: UiDriver, input_key: str,
                                   go_key: Optional[str] = 'search_go',
                                   require_go_enabled: bool = True) -> None:
    """Commit/dismiss a confirmed IME without risking Back navigation."""
    ime_visible = _ime_window_visible()
    if ime_visible is None:
        raise LocatorOrSyncError(
            'LOCATOR_OR_SYNC_FAILURE: IME visibility unknown; refusing unsafe Back'
        )
    if ime_visible:
        output = hdc_shell('uitest uiInput keyEvent Back', timeout=10)
        normalized = output.lower().replace('no error', '')
        if 'error' in normalized or 'fail' in normalized:
            raise LocatorOrSyncError(
                f'LOCATOR_OR_SYNC_FAILURE: IME dismissal failed: {output[:240]}'
            )
        time.sleep(0.5)
    if driver.find_component(BY.key(input_key)) is None:
        raise LocatorOrSyncError(
            f'LOCATOR_OR_SYNC_FAILURE: IME dismissal navigated away from {input_key!r}'
        )
    if go_key is None:
        return
    go = driver.find_component(BY.key(go_key))
    if go is None or not _valid_component_bounds(go):
        raise LocatorOrSyncError(
            f'LOCATOR_OR_SYNC_FAILURE: Go is not visible/clickable after IME dismissal: {go_key!r}'
        )
    is_clickable = getattr(go, 'isClickable', None)
    if require_go_enabled and callable(is_clickable) and not is_clickable():
        raise LocatorOrSyncError(
            f'LOCATOR_OR_SYNC_FAILURE: Go is disabled after IME dismissal: {go_key!r}'
        )


def enter_url_exact(driver: UiDriver, key: str, value: str,
                    go_key: Optional[str] = 'search_go',
                    require_go_enabled: bool = True) -> str:
    """Focus, clear, input, verify exactly, retry once, then dismiss the IME."""
    mismatches = []
    for attempt in range(2):
        _focus_clear_input(driver, key, value)
        matched, actual = poll_exact_input_value(driver, key, value)
        if matched:
            dismiss_url_ime_and_require_go(
                driver, key, go_key, require_go_enabled=require_go_enabled)
            return actual
        mismatches.append(actual)
    raise LocatorOrSyncError(
        f'LOCATOR_OR_SYNC_FAILURE: URL input transaction mismatch after retry: '
        f'key={key!r}, expected={value!r}, observed={mismatches!r}'
    )


def discovery_acknowledged(elements: list[dict]) -> bool:
    """Recognize Invalid URL, a discovered result, or unable-to-discover UI."""
    texts = [elem.get('text', '') for elem in elements if elem.get('text')]
    keys = {elem.get('id', '') for elem in elements}
    return bool(
        'Invalid URL' in texts
        or keys.intersection({'subscribe_feed', 'add_anyway'})
        or has_semantic_unavailable_error(texts)
    )


def tap_go_require_acknowledgement(driver: UiDriver, go_key: str = 'search_go',
                                   timeout: float = 5.0) -> str:
    """Tap the visible Go control and require a semantic discovery outcome."""
    go = driver.find_component(BY.key(go_key))
    if go is None or not _valid_component_bounds(go):
        raise LocatorOrSyncError(
            f'LOCATOR_OR_SYNC_FAILURE: Go is not visible/clickable: {go_key!r}'
        )
    bounds = go.getBounds()
    driver.click((bounds.left + bounds.right) // 2,
                 (bounds.top + bounds.bottom) // 2)
    deadline = time.time() + timeout
    while time.time() < deadline:
        elements = dump_elements()
        if discovery_acknowledged(elements):
            texts = [elem.get('text', '') for elem in elements if elem.get('text')]
            if 'Invalid URL' in texts:
                return 'invalid-url'
            if {elem.get('id', '') for elem in elements}.intersection({'subscribe_feed'}):
                return 'discovery-result'
            return 'unable-to-discover'
        time.sleep(0.3)
    raise ImplementationFailure(
        'Go produced no semantic acknowledgement: search mutation is inert '
        '(expected Invalid URL, discovery result, or unable-to-discover)'
    )


def has_semantic_unavailable_error(texts: list[str]) -> bool:
    """Recognize a user-visible discovery failure without requiring one sentence."""
    failure_tokens = (
        'unavailable', 'unable', 'invalid', 'failed', 'failure', 'error',
        'cannot', "can't", 'could not', 'offline', 'not found',
        'timed out', 'timeout',
    )
    discovery_tokens = ('feed', 'discover', 'download', 'url', 'network', 'remote')
    return any(
        any(token in text.lower() for token in failure_tokens)
        and any(token in text.lower() for token in discovery_tokens)
        for text in texts
    )


def _bool_state(value) -> Optional[bool]:
    """Normalize bool-like layout attributes without treating arbitrary text as true."""
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)) and value in (0, 1):
        return bool(value)
    if isinstance(value, str):
        normalized = value.strip().lower()
        if normalized in {'true', '1', 'yes', 'on', 'checked', 'selected'}:
            return True
        if normalized in {'false', '0', 'no', 'off', 'unchecked', 'unselected'}:
            return False
    return None


def exact_key_checked(elements: list[dict], key: str) -> Optional[bool]:
    """Return a consistent checked state for one spatial keyed control."""
    matches = [elem for elem in elements if elem.get('id') == key]
    groups = _same_visual_target_groups(matches, lambda elem: elem.get('bounds'))
    if len(groups) != 1:
        return None
    states = {_bool_state(elem.get('checked')) for elem in groups[0]}
    states.discard(None)
    return states.pop() if len(states) == 1 else None


def _delete_choice_elements(elements: list[dict], feed_title: str) -> list[dict]:
    """Return exact title nodes; modal position identifies the sole active choice."""
    return [
        elem for elem in elements
        if elem.get('text') == feed_title and elem.get('bounds')
    ]


def delete_selection_acknowledged(elements: list[dict], feed_title: str) -> bool:
    """Prove the exact choice through checked state or its selected status text."""
    selected_text = f'Selected for deletion: {feed_title}'
    if any(elem.get('text') == selected_text and elem.get('bounds') for elem in elements):
        return True
    matches = _delete_choice_elements(elements, feed_title)
    groups = _same_visual_target_groups(matches, lambda elem: elem.get('bounds'))
    active_groups = [
        group for group in groups
        if any(0 <= elem['bounds'][0] < elem['bounds'][2] <= 720 and
               0 <= elem['bounds'][1] < elem['bounds'][3] <= 1280
               for elem in group)
    ]
    if not active_groups:
        return False
    active = max(active_groups, key=lambda group: max(elem['bounds'][1] for elem in group))
    states = {_bool_state(elem.get('checked')) for elem in active}
    states.discard(None)
    return states == {True}


def find_delete_choice_bounds(feed_title: str) -> tuple[int, int, int, int] | None:
    """Resolve the exact checked-capable feed choice inside the open dialog."""
    matches = _delete_choice_elements(dump_elements(), feed_title)
    groups = _same_visual_target_groups(matches, lambda elem: elem.get('bounds'))
    active_groups = [
        group for group in groups
        if any(0 <= elem['bounds'][0] < elem['bounds'][2] <= 720 and
               0 <= elem['bounds'][1] < elem['bounds'][3] <= 1280
               for elem in group)
    ]
    if not active_groups:
        return None
    # The modal is centered above the retained drawer/main semantics; its choice
    # is the lowest on-screen checked-capable exact-title target.
    active = max(active_groups, key=lambda group: max(elem['bounds'][1] for elem in group))
    return max(active, key=lambda elem: (
        (elem['bounds'][2] - elem['bounds'][0]) *
        (elem['bounds'][3] - elem['bounds'][1])
    ))['bounds']


def tap_delete_choice_hdc(feed_title: str) -> bool:
    bounds = find_delete_choice_bounds(feed_title)
    if bounds is None:
        return False
    left, top, right, bottom = bounds
    hdc_shell(f'uitest uiInput click {(left + right) // 2} {(top + bottom) // 2}')
    time.sleep(1.0)
    return True


def wait_for_delete_selection(feed_title: str,
                              timeout: float = 3.0) -> bool:
    """Poll fresh layouts for one exact selected delete-dialog choice."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        if delete_selection_acknowledged(dump_elements(), feed_title):
            return True
        time.sleep(0.3)
    return False


def require_unique_component(driver: UiDriver, selector, label: str):
    """Resolve exactly one required public control or fail with a typed category."""
    try:
        matches = driver.find_all_components(selector) or []
    except Exception as exc:
        raise LocatorOrSyncError(
            f'LOCATOR_OR_SYNC_FAILURE: required control lookup failed: '
            f'label={label!r}: {exc}'
        ) from exc
    if not matches:
        raise ShellContractBrokenError(
            f'missing required public control={label!r}'
        )
    if len(matches) != 1:
        raise LocatorOrSyncError(
            f'LOCATOR_OR_SYNC_FAILURE: required control is not unique: '
            f'label={label!r}, matches={len(matches)}'
        )
    return matches[0]


def feed_list_acknowledged(elements: list[dict]) -> bool:
    """Require stable feed-list route anchors, not drawer/content text alone."""
    keys = {elem.get('id', '') for elem in elements}
    texts = {elem.get('text', '') for elem in elements}
    stable_controls = keys.intersection({
        'navigation_drawer_button', 'overflow_menu_button', 'fab_mark_read',
    })
    public_route = texts.intersection({'All Feeds', 'Nothing to read here', 'Nothing to read'})
    return bool(stable_controls and public_route)


def foreground_bundle_from_dump(raw: str) -> str:
    """Extract the foreground bundle from an ability-manager dump."""
    lines = raw.splitlines()
    for idx, line in enumerate(lines):
        match = re.search(r'(?:bundle|process) name \[([^\]]+)\]', line, re.IGNORECASE)
        if not match:
            continue
        block_lines = []
        for following in lines[idx + 1:idx + 8]:
            if re.search(r'(?:bundle|process) name \[[^\]]+\]', following, re.IGNORECASE):
                break
            block_lines.append(following)
        block = '\n'.join(block_lines).lower()
        if 'state #foreground' in block or 'app state #foreground' in block:
            return match.group(1)
    return ''


def wait_for_feed_list_hdc(timeout: float = 5.0) -> bool:
    """Wait for the feed list using a fresh HDC layout, avoiding Hypium wait races."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        if feed_list_acknowledged(dump_elements()):
            return True
        time.sleep(0.4)
    return False


# -------------------------------------------------------------------------
# App lifecycle
# -------------------------------------------------------------------------

def launch_app(surface: Optional[str] = None, fixture: Optional[str] = None,
               source: Optional[str] = None, clear_data: bool = False) -> str:
    """Start Feeder through the public UI-shell launch contract."""
    if clear_data:
        hdc_shell(f'aa force-stop {BUNDLE}')
        clean_output = hdc_shell(f'bm clean -n {BUNDLE} -d', timeout=15)
        if re.search(r'(?:error|failed|invalid)[:\s]', clean_output, re.IGNORECASE):
            raise RuntimeError(
                f'INFRASTRUCTURE_FAILURE: could not reset {BUNDLE} data: {clean_output}'
            )
        time.sleep(0.8)

    cmd = f'aa start -a {ABILITY} -b {BUNDLE}'
    if surface:
        cmd += f' --ps benchmark_surface {shlex.quote(surface)}'
    if fixture:
        cmd += f' --ps benchmark_fixture {shlex.quote(fixture)}'
    if source:
        cmd += f' --ps source {shlex.quote(source)}'
    return hdc_shell(cmd)


def restart_app(surface: Optional[str] = None) -> str:
    """Force-stop then cold-start the app (clean window/route state)."""
    hdc_shell(f'aa force-stop {BUNDLE}')
    time.sleep(1)
    return launch_app(surface=surface)


def foreground_bundle() -> str:
    """Return the bundle currently reported in the foreground, if identifiable."""
    return foreground_bundle_from_dump(hdc_shell('aa dump -a 2>/dev/null'))


def is_app_foreground() -> bool:
    """Return True iff the Feeder ability is the top foreground ability."""
    return foreground_bundle() == BUNDLE


def top_resumed_activity() -> str:
    """Return the top resumed ability name."""
    out = hdc_shell('aa dump -a 2>/dev/null | head -1')
    return out.strip()


def dump_layout(name: str, out_dir: str = 'ui_dumps') -> str:
    """Capture the current layout to <out_dir>/<name>.json for grounding."""
    os.makedirs(out_dir, exist_ok=True)
    hdc_shell('uitest dumpLayout')
    listing = hdc_shell('ls -t /data/local/tmp/layout_*.json 2>/dev/null | head -1').strip()
    if not listing:
        return ''
    raw = hdc_shell(f'cat {listing}')
    path = os.path.join(out_dir, f'{name}.json')
    with open(path, 'w', encoding='utf-8') as fh:
        fh.write(raw)
    return path


# =========================================================================
# Per-test precondition setup helpers
#
# Each `setup_<scenario>` establishes ONE spec's GIVEN before the test drives
# the action: seed the required state, navigate to the required state, set
# the required prefs/mode, clear unrelated state. Tests MUST be isolated
# (no cross-test pollution, no run-order dependence) -- each test owns its
# own precondition setup via these helpers. cleanup.clean_restart force-stops
# BEFORE each setup so the precondition is laid down on a clean process.
# =========================================================================

def setup_feed_list_with_items(driver: UiDriver) -> None:
    """GIVEN: app cold-launched at the feed list with items visible.
    The baseline precondition for most feed list specs."""
    from .cleanup import clean_restart
    clean_restart(driver)
    from .labels import L
    # Wait for either feed items or the "All Feeds" title (implies items exist)
    wait_for_any(driver, [L['toolbar_title_all_feeds'], L['empty_nothing_to_read']], timeout=8)


def setup_drawer_open(driver: UiDriver) -> None:
    """GIVEN: the navigation drawer is open showing feeds and tags.
    Used by drawer navigation specs."""
    from .pages import go_to_drawer
    go_to_drawer(driver)


def setup_article_reader_open(driver: UiDriver) -> None:
    """GIVEN: an article is open in the Article Reader screen.
    Used by article reader specs."""
    from .pages import go_to_feed_list, open_first_article
    go_to_feed_list(driver)
    open_first_article(driver)


def setup_search_feed_screen(driver: UiDriver) -> None:
    """GIVEN: the Search Feed screen is displayed.
    Used by feed search specs."""
    from .pages import go_to_search_feed
    go_to_search_feed(driver)


def setup_add_feed_screen(driver: UiDriver) -> None:
    """GIVEN: the Add Feed screen is displayed.
    Used by add feed / toggle specs."""
    from .pages import go_to_add_feed
    go_to_add_feed(driver)


def setup_edit_feed_screen(driver: UiDriver) -> None:
    """GIVEN: the Edit Feed screen is displayed for an existing feed.
    Used by edit feed specs."""
    from .pages import go_to_edit_feed
    go_to_edit_feed(driver)


def setup_settings_screen(driver: UiDriver) -> None:
    """GIVEN: the Settings screen is displayed.
    Used by settings toggle / selector specs."""
    from .pages import go_to_settings
    go_to_settings(driver)


def setup_sync_screen(driver: UiDriver) -> None:
    """GIVEN: the Device Sync screen is displayed.
    Used by sync specs."""
    from .pages import go_to_sync_screen
    go_to_sync_screen(driver)


def setup_text_settings_screen(driver: UiDriver) -> None:
    """GIVEN: the Text Settings screen is displayed.
    Used by font/text settings specs."""
    from .pages import go_to_text_settings
    go_to_text_settings(driver)


def setup_overflow_menu_open(driver: UiDriver) -> None:
    """GIVEN: the feed list overflow menu is open.
    Used by overflow menu action specs."""
    from .pages import go_to_feed_list, open_overflow_menu
    go_to_feed_list(driver)
    open_overflow_menu(driver)


def setup_context_menu_on_item(driver: UiDriver) -> None:
    """GIVEN: a feed item's context menu is open.
    Used by context menu action specs."""
    from .pages import go_to_feed_list, long_press_first_feed_item
    go_to_feed_list(driver)
    long_press_first_feed_item(driver)


def setup_filter_menu_open(driver: UiDriver) -> None:
    """GIVEN: the filter dropdown menu is open.
    Used by filter toggle specs."""
    from .pages import go_to_feed_list, open_filter_menu
    go_to_feed_list(driver)
    open_filter_menu(driver)


def setup_block_list_dialog(driver: UiDriver) -> None:
    """GIVEN: the block list dialog is open from Settings.
    Used by block list add/remove/toggle specs."""
    from .pages import go_to_settings, open_block_list_dialog
    go_to_settings(driver)
    open_block_list_dialog(driver)


def setup_delete_feed_dialog(driver: UiDriver) -> None:
    """GIVEN: the delete feed dialog is open.
    Used by delete feed spec."""
    from .pages import go_to_feed_list, open_delete_feed_dialog
    go_to_feed_list(driver)
    open_delete_feed_dialog(driver)


def setup_edit_feed_selection_dialog(driver: UiDriver) -> None:
    """GIVEN: the edit feed selection dialog is open (multiple feeds visible).
    Used by edit feed selection spec."""
    from .pages import go_to_feed_list, open_edit_feed_selection_dialog
    go_to_feed_list(driver)
    open_edit_feed_selection_dialog(driver)


def first_feed_item_title(driver: UiDriver) -> str:
    """Return the text of the first visible feed item (article title).
    Used as a generic anchor for item-driven specs."""
    from .labels import L
    # Try to find any text that is a feed item title (not toolbar or empty state).
    # The feed list items have titles displayed as text nodes.
    # We look for text nodes in the feed list area (below toolbar).
    try:
        all_texts = dump_texts(driver)
        # Filter out known toolbar/label texts and return first candidate.
        skip = set(L.values())
        for t in all_texts:
            if t and t not in skip and len(t) > 3:
                return t
    except Exception:
        pass
    return ''
