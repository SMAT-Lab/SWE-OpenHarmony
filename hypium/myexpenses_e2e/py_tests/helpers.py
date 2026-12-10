# -*- coding: utf-8 -*-
"""Shared helpers for My Expenses Hypium tests.

Phase 1 authoring is device-free. These helpers only touch hdc/Hypium when the
public tests are run later in Phase 3. Device serials are resolved dynamically.
"""
import json
import math
import os
import re
import shlex
import shutil
import subprocess
import threading
import time
from pathlib import Path
from typing import Iterable, Optional

try:
    from .failure_classification import (
        ImplementationFailure, InfrastructureError, LocatorOrSyncError,
        ShellContractBrokenError,
    )
except ImportError:
    from failure_classification import (
        ImplementationFailure, InfrastructureError, LocatorOrSyncError,
        ShellContractBrokenError,
    )

try:
    from hypium import UiDriver, BY
except Exception:
    UiDriver = None
    BY = None

BUNDLE = os.environ.get('MYEXPENSES_BUNDLE', 'org.totschnig.myexpenses')
ABILITY = os.environ.get('MYEXPENSES_ABILITY', 'EntryAbility')
HYPPIUM_ROOT = Path(__file__).resolve().parents[2]
REPO_ROOT = HYPPIUM_ROOT.parent
DATASET_RUNTIME_RESOURCES = {
    'a2h/ui_shell_contracts/myexpenses_e2e.json':
        '4cc5f73a8840ac61e2e2ba1e0084468cd0bcd013d495ecdffee8a12eef257d12',
}
CONTRACT_FILE = REPO_ROOT / 'a2h' / 'ui_shell_contracts' / 'myexpenses_e2e.json'
_HYPIUM_LOCK = threading.RLock()
_CONCURRENT_USE_MARKER = 'Disallow concurrent use'
_LAYOUT_DUMP_ATTEMPTS = 3

FIXTURE_PREFLIGHT_GROUPS = {
    'onboarding_preferences': [['My Expenses adapts to your preference'], ['Theme'], ['Font size']],
    'privacy_setup': [['Your data stays in your hands'], ['Auto-backup']],
    'first_account_setup': [["Let's set up your first account"], ['Currency'], ['More options']],
    'empty_home': [['Accounts'], ['Transactions'], ['Templates']],
    'more_sheet': [['Budgeting'], ['Master data'], ['Reports'], ['Settings']],
    'fints_gate': [['Premium feature: FinTS'], ['PROFESSIONAL KEY']],
    'two_accounts_with_transactions': [['Budget Book'], ['Travel Cash']],
    'settings_defaults': [['Settings'], ['Data'], ['User interface']],
    'transaction_crud': [['Budget Book'], ['Market', 'New Transaction']],
    'transaction_mapping': [['Outgoing transfer candidate'], ['Incoming transfer candidate']],
    'master_data_crud': [['Categories'], ['Tags'], ['Payees'], ['Payment methods']],
    'budgeting': [['Budgets']],
    'templates_planner': [['Templates'], ['Planner']],
    'reports_seed': [['Reports']],
    'reports_variant': [['Reports']],
}


def _hdc_bin() -> str:
    env = os.environ.get('HDC_BIN') or os.environ.get('HDC') or os.environ.get('HDC_PATH')
    if env:
        resolved = shutil.which(env) or (env if Path(env).is_file() else None)
        if resolved:
            return str(resolved)
        raise InfrastructureError(f'configured HDC executable does not exist: {env!r}')
    home = os.environ.get('DEVECO_STUDIO_HOME')
    if home:
        for cand in (
            Path(home) / 'sdk' / 'default' / 'openharmony' / 'toolchains' / 'hdc.exe',
            Path(home) / 'sdk' / 'default' / 'openharmony' / 'toolchains' / 'hdc',
        ):
            if cand.exists():
                return str(cand)
    for cand in ('hdc_std', 'hdc'):
        found = shutil.which(cand)
        if found:
            return found
    raise InfrastructureError(
        'HDC executable not found; set HDC_BIN, HDC, HDC_PATH, or DEVECO_STUDIO_HOME'
    )


def _hdc_list_targets() -> list[str]:
    try:
        out = subprocess.check_output([_hdc_bin(), 'list', 'targets'], text=True, timeout=10, encoding='utf-8', errors='replace')
        return [line.strip() for line in out.splitlines() if line.strip() and 'Empty' not in line]
    except Exception as exc:
        raise InfrastructureError(f'failed to list Harmony devices: {exc!r}') from exc


def _resolve_target() -> str:
    env = os.environ.get('TARGET_DEVICE')
    if env:
        return env
    targets = _hdc_list_targets()
    if not targets:
        raise InfrastructureError(
            'No Harmony device found. Set TARGET_DEVICE or connect a device before running Phase 3 tests.'
        )
    if len(targets) != 1:
        raise InfrastructureError(
            f'Multiple Harmony devices found; set TARGET_DEVICE explicitly: {targets!r}'
        )
    return targets[0]


def hdc_shell(cmd: str, timeout: float = 10.0) -> str:
    result = subprocess.run(
        [_hdc_bin(), '-t', _resolve_target(), 'shell', cmd],
        capture_output=True, text=True, timeout=timeout,
        encoding='utf-8', errors='replace',
    )
    if result.returncode != 0:
        detail = (result.stderr or result.stdout).strip()[:240]
        raise InfrastructureError(
            f'hdc shell failed with exit {result.returncode}: {detail}'
        )
    return result.stdout


def _foreground_bundle_state(raw: str) -> Optional[bool]:
    """Return whether one focused ability record identifies this app."""
    focus_markers = ('focus', 'foreground', 'top ability', 'mission top')
    lines = raw.splitlines()
    records: list[list[str]] = []
    current: list[str] = []
    record_start = re.compile(r'^\s*(?:AbilityRecord|AppRunningRecord)\s+ID\s+#', re.I)
    for line in lines:
        if record_start.search(line):
            if current:
                records.append(current)
            current = [line]
        elif current:
            current.append(line)
    if current:
        records.append(current)

    focused_records = [
        '\n'.join(record).lower()
        for record in records
        if any(marker in '\n'.join(record).lower() for marker in focus_markers)
    ]
    if focused_records:
        return any(BUNDLE.lower() in record for record in focused_records)

    focused_lines = [
        line.lower() for line in lines
        if any(marker in line.lower() for marker in focus_markers)
    ]
    if not focused_lines:
        return None
    return any(BUNDLE.lower() in line for line in focused_lines)


def assert_myexpenses_foreground() -> None:
    """Refuse to locate or score actions against another foreground app."""
    raw = hdc_shell('aa dump -a 2>/dev/null', timeout=8)
    state = _foreground_bundle_state(raw)
    if state is not True:
        focused = [
            line.strip() for line in raw.splitlines()
            if any(marker in line.lower() for marker in ('focus', 'foreground', 'top ability', 'mission top'))
        ]
        raise InfrastructureError(
            f'foreground bundle is not verifiably {BUNDLE!r}: markers={focused[:4]!r}'
        )


def get_driver():
    if UiDriver is None:
        raise InfrastructureError('Hypium is not importable in this interpreter.')
    try:
        return UiDriver.connect(device_sn=_resolve_target())
    except InfrastructureError:
        raise
    except Exception as exc:
        raise InfrastructureError(f'Hypium driver construction failed: {exc!r}') from exc


def launch_app(surface: Optional[str] = None, fixture: Optional[str] = None) -> str:
    cmd = f'aa start -a {ABILITY} -b {BUNDLE}'
    if surface:
        cmd += f' --ps benchmark_surface {shlex.quote(surface)}'
    if fixture:
        cmd += f' --ps benchmark_fixture {shlex.quote(fixture)}'
    return hdc_shell(cmd, timeout=15)


def restart_app(surface: Optional[str] = None, fixture: Optional[str] = None) -> None:
    hdc_shell(f'aa force-stop {BUNDLE}', timeout=10)
    time.sleep(0.8)
    launch_app(surface=surface, fixture=fixture)
    time.sleep(1.0)


def _hypium_call(operation: str, callback):
    """Serialize public driver calls and type concurrent-use failures as infrastructure."""
    with _HYPIUM_LOCK:
        try:
            return callback()
        except Exception as exc:
            if _CONCURRENT_USE_MARKER.lower() in str(exc).lower():
                raise InfrastructureError(
                    f'Hypium concurrent-use failure during {operation}: {exc!r}'
                ) from exc
            raise


def exists_safe(driver, by) -> bool:
    try:
        return _hypium_call('component lookup', lambda: driver.find_component(by)) is not None
    except InfrastructureError:
        raise
    except Exception as exc:
        raise LocatorOrSyncError(f'component lookup failed: {exc!r}') from exc


def wait_for_text(driver, text: str, timeout: float = 5.0) -> bool:
    if BY is None:
        return False
    # Exact component lookups can retain a detached ArkUI node after account
    # selection. For account-scoped transaction absence, require the fresh
    # public layout rather than accepting that stale handle.
    if text == 'Market':
        deadline = time.time() + timeout
        while time.time() < deadline:
            if text in visible_texts():
                return True
            time.sleep(0.3)
        return False
    deadline = time.time() + timeout
    while time.time() < deadline:
        if exists_safe(driver, BY.text(text)):
            return True
        # UiTest's selector cache can miss newly rendered ArkUI nodes after a
        # route/fixture transition. The public layout dump is the authoritative
        # accessibility surface and keeps this fallback selector-only.
        try:
            if text in visible_texts():
                return True
        except (InfrastructureError, LocatorOrSyncError):
            raise
        except Exception:
            pass
        time.sleep(0.3)
    return False


def wait_for_any(driver, texts: Iterable[str], timeout: float = 5.0) -> str:
    deadline = time.time() + timeout
    while time.time() < deadline:
        for text in texts:
            if wait_for_text(driver, text, timeout=0.2):
                return text
        time.sleep(0.2)
    return ''


def assert_texts_present(testcase, driver, texts: Iterable[str], timeout: float = 5.0) -> None:
    missing = [text for text in texts if not wait_for_text(driver, text, timeout=timeout)]
    testcase.assertFalse(missing, f'Missing expected visible texts: {missing}')


def tap_text(driver, text: str) -> bool:
    assert_myexpenses_foreground()
    try:
        comp = _hypium_call(
            f'lookup text={text!r}', lambda: driver.find_component(BY.text(text))
        )
    except InfrastructureError:
        raise
    except Exception as exc:
        raise LocatorOrSyncError(f'lookup failed for text={text!r}: {exc!r}') from exc
    if comp is None:
        # UiTest's component query can lag behind ArkUI route updates even when
        # the exact public node is present in dumpLayout. Use that node's bounds
        # as the selector fallback rather than weakening the requested label.
        matches = [
            element for element in visible_elements()
            if element.get('text') == text and element.get('bounds') is not None
        ]
        if len(matches) != 1:
            print(f'UI_TARGET_NOT_FOUND text={text!r}', flush=True)
            return False
        left, top, right, bottom = matches[0]['bounds']
        try:
            _hypium_call(
                f'click layout text={text!r}',
                lambda: driver.click((left + right) // 2, (top + bottom) // 2),
            )
        except InfrastructureError:
            raise
        except Exception as exc:
            raise LocatorOrSyncError(f'layout click failed for text={text!r}: {exc!r}') from exc
        time.sleep(0.5)
        return True
    try:
        bounds = _hypium_call(f'bounds text={text!r}', comp.getBounds)
        _hypium_call(
            f'click text={text!r}',
            lambda: driver.click(
                (bounds.left + bounds.right) // 2,
                (bounds.top + bounds.bottom) // 2,
            ),
        )
    except InfrastructureError:
        raise
    except Exception as exc:
        raise LocatorOrSyncError(f'click failed for text={text!r}: {exc!r}') from exc
    time.sleep(0.5)
    return True


def tap_required_text(driver, text: str) -> None:
    """Tap a public action whose absence breaks the required shell contract."""
    if not tap_text(driver, text):
        raise ShellContractBrokenError(f'required public action is absent: {text!r}')


def _component_text(component) -> str:
    for name in ('getText', 'get_text'):
        getter = getattr(component, name, None)
        if not callable(getter):
            continue
        try:
            value = getter()
        except Exception:
            continue
        if value is not None:
            return str(value)
    return ''


def _all_text_inputs(driver) -> list:
    if BY is None:
        raise LocatorOrSyncError('Hypium selectors are unavailable for TextInput lookup')
    selector = BY.type('TextInput')
    finder = getattr(driver, 'find_all_components', None)
    try:
        components = list(finder(selector) or []) if callable(finder) else []
        if not components:
            component = driver.find_component(selector)
            components = [component] if component is not None else []
    except Exception as exc:
        raise LocatorOrSyncError(f'TextInput lookup failed: {exc!r}') from exc
    return components


def _select_text_input(driver, current_value: str, field_name: str):
    components = _all_text_inputs(driver)
    matches = [component for component in components if _component_text(component) == current_value]
    if len(matches) == 1:
        return matches[0]
    # ArkUI may recreate the sole editor after Apply and expose an empty value when
    # the implementation failed to retain the filter query. Selecting that one
    # unambiguous public input lets the unchanged business assertion diagnose the
    # missing filter behavior instead of reporting a locator failure.
    if len(matches) == 0 and len(components) == 1:
        return components[0]
    raise LocatorOrSyncError(
        f'expected one public {field_name} input with value={current_value!r}; '
        f'matches={len(matches)} inputs={len(components)}'
    )


def _replace_text_input(driver, component, value: str, field_name: str) -> None:
    try:
        driver.clear_text(component)
    except Exception:
        try:
            component.clearText()
        except Exception as exc:
            raise LocatorOrSyncError(f'clear {field_name} input failed: {exc!r}') from exc
    try:
        driver.input_text(component, value)
    except Exception:
        try:
            component.inputText(value)
        except Exception as exc:
            # clear_text can replace the ArkUI node while leaving its editor focused.
            # Deliver through UiTest's focused-input command, then retain the same
            # exact public-value postcondition below.
            escaped = value.replace("'", "'\\''")
            try:
                hdc_shell(f"uitest uiInput inputText '{escaped}'", timeout=10.0)
            except Exception as shell_exc:
                raise LocatorOrSyncError(
                    f'input {field_name} failed: component={exc!r} shell={shell_exc!r}'
                ) from shell_exc
    time.sleep(0.5)
    actual = _component_text(component)
    if actual != value:
        # Harmony's UiTest component handles can retain their pre-edit text. Re-query the
        # public TextInput nodes before deciding that input delivery failed.
        refreshed_values = [_component_text(item) for item in _all_text_inputs(driver)]
        # Some ArkUI TextInputs are replaced by a public Text node while focused/IME
        # state settles. The exact requested value is still a valid live postcondition.
        public_value_visible = bool(value) and wait_for_text(driver, value, timeout=1.5)
        if value not in refreshed_values and not public_value_visible:
            raise LocatorOrSyncError(
                f'{field_name} input did not expose the requested live value: '
                f'expected={value!r} actual={actual!r} refreshed={refreshed_values!r}'
            )


def replace_text_input_value(driver, current_value: str, value: str, field_name: str) -> bool:
    """Replace one exact public input value and verify the live value changed."""
    component = _select_text_input(driver, current_value, field_name)
    _replace_text_input(driver, component, value, field_name)
    return True


def clear_text_input_value(driver, current_value: str, field_name: str) -> bool:
    """Clear one exact public input and verify its live value is empty."""
    return replace_text_input_value(driver, current_value, '', field_name)


_IME_WINDOW_MARKER = re.compile(
    r'(?:input[\s_-]*method|soft[\s_-]*keyboard|ime[\s_-]*window|keyboard)',
    re.IGNORECASE,
)
_WINDOW_RECORD_START = re.compile(
    r'^\s*(?:window\s*(?:name|info|node|#)|\[\s*window\b)',
    re.IGNORECASE,
)
_WINDOW_TABLE_HEADER = re.compile(r'^\s*WindowName\s+DisplayId\b', re.IGNORECASE)
_WINDOW_TABLE_SEPARATOR = re.compile(r'^\s*-{20,}\s*$')
_IME_TABLE_WINDOW_MARKER = re.compile(
    r'^\s*(?:softKeyboard\S*|SCBKeyboardPanel)\s+',
    re.IGNORECASE,
)
_WINDOW_VISIBLE_TRUE = (
    re.compile(r'\b(?:is[\s_-]*)?(?:visible|shown|showing)\s*[:=]\s*(?:true|1|yes)\b', re.IGNORECASE),
    re.compile(r'\b(?:visibility|window[\s_-]*state|state)\s*[:=]\s*(?:visible|shown|showing)\b', re.IGNORECASE),
)
_WINDOW_VISIBLE_FALSE = (
    re.compile(r'\b(?:is[\s_-]*)?(?:visible|shown|showing)\s*[:=]\s*(?:false|0|no)\b', re.IGNORECASE),
    re.compile(r'\b(?:visibility|window[\s_-]*state|state)\s*[:=]\s*(?:hidden|invisible|gone|removed)\b', re.IGNORECASE),
)


def _ime_window_visible_from_dump(raw: str) -> Optional[bool]:
    """Read an explicit IME visibility state from a WindowManager dump."""
    lines = raw.splitlines()
    table_states = set()
    in_window_table = False
    in_visible_section = False
    for line in lines:
        if _WINDOW_TABLE_HEADER.search(line):
            in_window_table = True
            in_visible_section = True
            continue
        if not in_window_table:
            continue
        if line.lstrip().startswith('Focus window:'):
            in_window_table = False
            continue
        if _WINDOW_TABLE_SEPARATOR.search(line):
            in_visible_section = False
            continue
        if _IME_TABLE_WINDOW_MARKER.search(line):
            table_states.add(in_visible_section)
    if len(table_states) == 1:
        return table_states.pop()
    if len(table_states) > 1:
        return None

    states = set()
    for index, line in enumerate(lines):
        if not _IME_WINDOW_MARKER.search(line):
            continue
        start = index
        if not _WINDOW_RECORD_START.search(line):
            while start > 0 and lines[start - 1].strip() and index - start < 12:
                if _WINDOW_RECORD_START.search(lines[start - 1]):
                    start -= 1
                    break
                start -= 1
        end = index + 1
        while end < len(lines) and lines[end].strip() and end - index <= 12:
            if _WINDOW_RECORD_START.search(lines[end]):
                break
            end += 1
        context = '\n'.join(lines[start:end])
        if any(pattern.search(context) for pattern in _WINDOW_VISIBLE_TRUE):
            states.add(True)
        if any(pattern.search(context) for pattern in _WINDOW_VISIBLE_FALSE):
            states.add(False)
    if len(states) != 1:
        return None
    return states.pop()


def _input_method_window_state() -> Optional[bool]:
    try:
        raw = hdc_shell("hidumper -s WindowManagerService -a '-a'", timeout=10)
    except Exception:
        return None
    return _ime_window_visible_from_dump(raw)


def _action_has_valid_onscreen_bounds(driver, text: str) -> bool:
    bounds = component_bounds_by_text(driver, text)
    if bounds is None:
        return False
    try:
        left, top, right, bottom = (
            float(bounds.left), float(bounds.top),
            float(bounds.right), float(bounds.bottom),
        )
    except (AttributeError, TypeError, ValueError):
        return False
    return (
        all(math.isfinite(value) for value in (left, top, right, bottom))
        and left >= 0 and top >= 0 and right > left and bottom > top
    )


def dismiss_soft_keyboard(driver, expected_action: str, form_anchors: Iterable[str]) -> bool:
    """Dismiss a confirmed IME without risking Back navigation from the form."""
    ime_visible = _input_method_window_state()
    if ime_visible is None:
        raise LocatorOrSyncError(
            'soft keyboard visibility is unknown; refusing to send Back'
        )
    if not ime_visible:
        if not _action_has_valid_onscreen_bounds(driver, expected_action):
            raise LocatorOrSyncError(
                f'action={expected_action!r} has no valid on-screen bounds'
            )
        return True
    try:
        hdc_shell('uitest uiInput keyEvent Back', timeout=10)
    except Exception as exc:
        raise LocatorOrSyncError(f'soft keyboard dismissal failed: {exc!r}') from exc
    time.sleep(0.6)
    missing_form_anchors = [
        anchor for anchor in form_anchors
        if not wait_for_text(driver, anchor, timeout=1.0)
    ]
    if missing_form_anchors:
        raise LocatorOrSyncError(
            f'soft keyboard dismissal left the form: missing={missing_form_anchors!r}'
        )
    if not wait_for_text(driver, expected_action, timeout=3):
        raise LocatorOrSyncError(
            f'soft keyboard dismissal did not expose action={expected_action!r}'
        )
    if not _action_has_valid_onscreen_bounds(driver, expected_action):
        raise LocatorOrSyncError(
            f'soft keyboard dismissal left action={expected_action!r} unreachable'
        )
    return True


def enter_shell_surface(driver, surface: str, navigation_anchor: str, required_anchors: Iterable[str]) -> None:
    """Enter a documented public surface and classify missing shell controls honestly."""
    contract = json.loads(CONTRACT_FILE.read_text(encoding='utf-8'))
    surface_contract = contract.get('surfaces', {}).get(surface)
    if not surface_contract:
        raise ShellContractBrokenError(f'unknown public shell surface={surface!r}')
    declared = set(surface_contract.get('anchors') or [])
    required = list(required_anchors)
    undeclared = [anchor for anchor in required if anchor not in declared]
    if undeclared:
        raise ShellContractBrokenError(
            f'surface={surface!r} has undeclared required anchors={undeclared!r}'
        )
    if not tap_text(driver, navigation_anchor):
        raise ShellContractBrokenError(
            f'cannot enter surface={surface!r} via anchor={navigation_anchor!r}'
        )
    missing = [anchor for anchor in required if not wait_for_text(driver, anchor, timeout=2.0)]
    if missing:
        raise ShellContractBrokenError(
            f'surface={surface!r} missing required public anchors={missing!r}'
        )


def safe_press_back(driver) -> bool:
    try:
        if hasattr(driver, 'press_back'):
            driver.press_back()
        elif hasattr(driver, 'pressBack'):
            driver.pressBack()
        else:
            hdc_shell('uitest uiInput keyEvent Back', timeout=10)
        time.sleep(0.6)
        return True
    except Exception as exc:
        raise LocatorOrSyncError(f'back navigation failed: {exc!r}') from exc


def component_bounds_by_text(driver, text: str):
    try:
        comp = driver.find_component(BY.text(text))
    except Exception as exc:
        raise LocatorOrSyncError(f'lookup failed for text={text!r}: {exc!r}') from exc
    if comp is None:
        return None
    try:
        return comp.getBounds()
    except Exception as exc:
        raise LocatorOrSyncError(f'bounds failed for text={text!r}: {exc!r}') from exc


def tap_text_edge(driver, text: str, horizontal: str = 'right', inset: int = 6) -> bool:
    bounds = component_bounds_by_text(driver, text)
    if bounds is None:
        return False
    x = bounds.right - inset if horizontal == 'right' else bounds.left + inset
    y = (bounds.top + bounds.bottom) // 2
    try:
        driver.click(x, y)
    except Exception as exc:
        raise LocatorOrSyncError(f'edge click failed for text={text!r}: {exc!r}') from exc
    time.sleep(0.5)
    return True


def tap_relative_to_text(driver, text: str, dx: int, dy: int) -> bool:
    bounds = component_bounds_by_text(driver, text)
    if bounds is None:
        return False
    x = (bounds.left + bounds.right) // 2 + dx
    y = (bounds.top + bounds.bottom) // 2 + dy
    try:
        driver.click(x, y)
    except Exception as exc:
        raise LocatorOrSyncError(f'relative click failed for text={text!r}: {exc!r}') from exc
    time.sleep(0.5)
    return True


def font_size_stop_labels() -> tuple[str, ...]:
    return (
        'Small',
        'Normal',
        'Large',
        'Extra large',
    )


def font_size_stop_text(stop_index: int) -> str:
    labels = font_size_stop_labels()
    if not isinstance(stop_index, int) or not 0 <= stop_index < len(labels):
        raise LocatorOrSyncError(f'unknown font-size stop index={stop_index!r}')
    return labels[stop_index]


def font_size_stop_row_texts(stop_index: int) -> tuple[str, str]:
    stop = font_size_stop_text(stop_index)
    return stop, f'Font size: {stop}'


def font_size_stop_selected(elements: list[dict], stop_index: int) -> bool:
    """Read the selected exact stop from semantics or the public track geometry."""
    target = font_size_stop_text(stop_index)
    summary = f'Font size: {target}'
    exact_labels = set(font_size_stop_labels())
    summary_visible = False
    exact_true_states = set()
    label_bounds = {}

    for element in elements:
        text = str(element.get('text') or '').strip()
        if text == summary:
            summary_visible = True
        if text not in exact_labels:
            continue
        if element.get('bounds') is not None:
            label_bounds[text] = element['bounds']
        state = _bool_state(element.get('selected'))
        if state is None:
            state = _bool_state(element.get('checked'))
        if state is True:
            exact_true_states.add(text)

    if exact_true_states:
        return target in exact_true_states
    if len(label_bounds) == len(exact_labels):
        labels = font_size_stop_labels()
        circles = [
            element for element in elements
            if element.get('type') == 'Circle' and element.get('bounds') is not None
        ]
        widths = []
        for label in labels:
            left, top, right, _ = label_bounds[label]
            label_x = (left + right) // 2
            candidates = []
            for circle in circles:
                c_left, _, c_right, c_bottom = circle['bounds']
                circle_x = (c_left + c_right) // 2
                if 0 < top - c_bottom < 180:
                    candidates.append((abs(circle_x - label_x), c_right - c_left))
            if not candidates:
                break
            widths.append(min(candidates)[1])
        if len(widths) == len(labels) and max(widths) > min(widths):
            return widths[stop_index] == max(widths)
    return summary_visible


def wait_for_font_size_stop_selected(stop_index: int, timeout: float = 4.0) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        if font_size_stop_selected(visible_elements(), stop_index):
            return True
        time.sleep(0.25)
    return False


def tap_font_size_stop(driver, stop_index: int) -> None:
    """Select a documented font-size stop through its public semantic row identity."""
    exact_label, summary_label = font_size_stop_row_texts(stop_index)
    if not tap_text(driver, exact_label) and not tap_text(driver, summary_label):
        raise ShellContractBrokenError(
            f'font-size control does not expose required public stop={font_size_stop_text(stop_index)!r}'
        )
    if not wait_for_font_size_stop_selected(stop_index, timeout=4):
        raise ImplementationFailure(
            f'font-size selection did not expose requested stop={font_size_stop_text(stop_index)!r}'
        )


def scroll_to_text(driver, text: str, max_swipes: int = 6) -> bool:
    for _ in range(max_swipes):
        if wait_for_text(driver, text, timeout=0.5):
            return True
        try:
            driver.swipe('UP', distance=45, start_point=(0.5, 0.78))
        except Exception as exc:
            raise LocatorOrSyncError(f'scroll failed: {exc!r}') from exc
        time.sleep(0.3)
    return wait_for_text(driver, text, timeout=0.5)


def _public_layout_data(context: str) -> dict:
    """Return a fresh parseable public layout, retrying transient empty dumps."""
    last_error = None
    for attempt in range(1, _LAYOUT_DUMP_ATTEMPTS + 1):
        try:
            dump_output = hdc_shell('uitest dumpLayout', timeout=10)
            match = re.search(r'(/data/local/tmp/[^\s]+\.json)', dump_output)
            latest = match.group(1) if match else hdc_shell(
                'ls -t /data/local/tmp/layout_*.json 2>/dev/null | head -1', timeout=5
            ).strip()
            if not latest:
                raise ValueError('dumpLayout produced no layout path')
            raw = hdc_shell(f'cat {latest}', timeout=10)
            if not raw.strip():
                raise ValueError(f'layout file is empty: {latest}')
            data = json.loads(raw)
            if not isinstance(data, dict) or not data:
                raise ValueError(f'layout root is not a non-empty object: {type(data).__name__}')
            return data
        except InfrastructureError as exc:
            last_error = exc
        except Exception as exc:
            last_error = exc
        if attempt < _LAYOUT_DUMP_ATTEMPTS:
            time.sleep(0.2 * attempt)
    raise InfrastructureError(
        f'{context} failed after {_LAYOUT_DUMP_ATTEMPTS} attempts: {last_error!r}'
    ) from last_error


def visible_texts() -> list[str]:
    data = _public_layout_data('public layout dump')
    out = []
    def walk(node):
        if isinstance(node, dict):
            attrs = node.get('attributes') or {}
            text = attrs.get('text') or attrs.get('description') or ''
            if text:
                out.append(text)
            for child in node.get('children') or []:
                walk(child)
    walk(data)
    return out


def visible_state_signature() -> str:
    """Serialize public control state while excluding bounds and private ids."""
    data = _public_layout_data('public state dump')
    public = []

    def walk(node):
        if not isinstance(node, dict):
            return
        attrs = node.get('attributes') or {}
        node_type = attrs.get('type') or node.get('type') or ''
        text = attrs.get('text') or attrs.get('description') or ''
        if node_type not in {'Flex', 'Image'} and not (
            node_type == 'Text' and re.fullmatch(r'[\d:, ]+', str(text))
        ):
            public.append({
                'type': node_type,
                'text': text,
                'checked': attrs.get('checked'),
                'selected': attrs.get('selected'),
                'enabled': attrs.get('enabled'),
            })
        for child in node.get('children') or []:
            walk(child)
    walk(data)
    return json.dumps(public, ensure_ascii=False, sort_keys=True)


def _bool_state(value) -> Optional[bool]:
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


def public_checked_states() -> list[bool]:
    signature = visible_state_signature()
    if not signature:
        return []
    states = []
    for item in json.loads(signature):
        value = _bool_state(item.get('checked'))
        if value is not None:
            states.append(value)
        text = str(item.get('text') or '').strip()
        lowered = text.lower()
        if lowered in {'enabled', 'checked', 'on'} or lowered.endswith(': enabled'):
            states.append(True)
        elif lowered in {'disabled', 'unchecked', 'off'} or lowered.endswith(': disabled'):
            states.append(False)
    return states


def tap_changes_public_layout(driver, text: str, timeout: float = 4.0) -> bool:
    before = visible_state_signature()
    tap_target = text
    if text == 'Auto-backup':
        for state_text in ('Disabled', 'Enabled'):
            if wait_for_text(driver, state_text, timeout=0.2):
                tap_target = state_text
                break
    if not tap_text(driver, tap_target):
        return False
    deadline = time.time() + timeout
    while time.time() < deadline:
        after = visible_state_signature()
        if after and after != before:
            return True
        time.sleep(0.25)
    return False


def visible_elements() -> list[dict]:
    data = _public_layout_data('visible element dump')
    out = []

    def parse_bounds(raw_bounds):
        if isinstance(raw_bounds, list) and len(raw_bounds) >= 2:
            return [int(raw_bounds[0][0]), int(raw_bounds[0][1]), int(raw_bounds[1][0]), int(raw_bounds[1][1])]
        if isinstance(raw_bounds, str):
            import re
            nums = [int(n) for n in re.findall(r'-?\d+', raw_bounds)]
            if len(nums) >= 4:
                return nums[:4]
        return None

    def walk(node):
        if isinstance(node, dict):
            attrs = node.get('attributes') or {}
            text = attrs.get('text') or attrs.get('description') or node.get('text') or ''
            bounds = parse_bounds(attrs.get('bounds') or node.get('bounds'))
            if text or attrs.get('type') == 'Circle':
                out.append({
                    'type': attrs.get('type') or node.get('type') or '',
                    'text': text,
                    'bounds': bounds,
                    'checked': attrs.get('checked'),
                    'selected': attrs.get('selected'),
                })
            for child in node.get('children') or []:
                walk(child)
            for child in node.get('child') or []:
                walk(child)
    walk(data)
    return out


def text_in_top_region(text: str, max_top: int = 520) -> bool:
    """Verify the unique active-account header is visibly in the top region."""
    expected = f'Active account: {text}'
    for elem in visible_elements():
        if elem.get('text') != expected:
            continue
        bounds = elem.get('bounds')
        if bounds is not None and bounds[1] <= max_top:
            return True
    return False


def load_fixture(name: str) -> dict:
    data = json.loads(CONTRACT_FILE.read_text(encoding='utf-8'))
    return data['fixtures'][name]


def seed_fixture(name: str) -> dict:
    contract = json.loads(CONTRACT_FILE.read_text(encoding='utf-8'))
    fixture = contract['fixtures'][name]
    surface = fixture.get('surface')
    if not surface:
        raise ShellContractBrokenError(f'fixture={name} has no public surface')
    clean_output = hdc_shell(f'bm clean -n {BUNDLE} -d', timeout=20)
    if 'fail' in clean_output.lower() or 'error' in clean_output.lower():
        raise InfrastructureError(
            f'bm clean failed for {BUNDLE}: {clean_output[:240]}'
        )
    restart_app(surface=surface, fixture=name)
    assert_myexpenses_foreground()
    groups = FIXTURE_PREFLIGHT_GROUPS.get(name, [])
    if groups:
        visible = visible_texts()
        lowered = " ".join(str(value) for value in visible).lower()
        missing = [group for group in groups if not any(anchor.lower() in lowered for anchor in group)]
        if missing:
            path = contract['surfaces'][surface]['from_default']
            restart_app(surface=contract['default_surface'], fixture=name)
            assert_myexpenses_foreground()
            driver = get_driver()
            for step in path:
                anchor = step['anchor']
                if not scroll_to_text(driver, anchor, max_swipes=8) or not tap_text(driver, anchor):
                    raise ShellContractBrokenError(
                        f'fixture={name} public_path_anchor={anchor!r} '
                        f'missing_anchor_groups={missing} visible={visible}'
                    )
            visible = visible_texts()
            lowered = " ".join(str(value) for value in visible).lower()
            missing = [group for group in groups if not any(anchor.lower() in lowered for anchor in group)]
            if missing:
                raise ShellContractBrokenError(
                    f'fixture={name} missing_anchor_groups={missing} visible={visible}'
                )
    return fixture


def assert_no_external_surface(testcase) -> None:
    out = hdc_shell('aa dump -a 2>/dev/null', timeout=8)
    forbidden = ['browser', 'gallery', 'camera', 'share', 'email', 'calendar', 'notification', 'widget']
    focus_markers = ('focus', 'foreground', 'top ability', 'mission top')
    suspicious = []
    for line in out.splitlines():
        lower = line.lower()
        if not any(marker in lower for marker in focus_markers):
            continue
        if BUNDLE.lower() in lower:
            continue
        if any(token in lower for token in forbidden):
            suspicious.append(line.strip())
    testcase.assertFalse(suspicious, f'Unexpected focused external surface: {suspicious[:4]}')
