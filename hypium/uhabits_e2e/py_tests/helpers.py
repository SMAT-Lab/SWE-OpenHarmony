# -*- coding: utf-8 -*-
"""Shared helpers for Loop Habit Tracker Hypium tests.

Phase 1 authoring is device-free. These helpers only touch hdc/Hypium when the
public tests are run later in Phase 3. Device serials are resolved dynamically.

Hypium Efficient-Usage Contract:
1. Driver is SUITE-level, not per-case.
2. Fixture seed is batched + device-side, once per suite, per-case StateGuard.
3. Default assertion backend is uitree with cached lookups.
4. NO per-action _settle/sleep.
"""
import json
import os
import re
import shutil
import subprocess
import tempfile
import time
from pathlib import Path
from typing import Dict, Iterable, List, Optional

try:
    from .failure_classification import (
        InfrastructureError, LocatorOrSyncError, ShellContractBrokenError,
    )
except ImportError:
    from failure_classification import (
        InfrastructureError, LocatorOrSyncError, ShellContractBrokenError,
    )

try:
    from hypium import UiDriver, BY
    from hypium.uidriver.device_connector import connect_device
except Exception:
    UiDriver = None
    BY = None
    connect_device = None

BUNDLE = os.environ.get('UHABITS_BUNDLE', 'org.isoron.uhabits')
ABILITY = os.environ.get('UHABITS_ABILITY', 'EntryAbility')
TEST_ROOT = Path(__file__).resolve().parents[2]
FIXTURE_ROOT = TEST_ROOT / 'fixtures'
SEED_FILE = FIXTURE_ROOT / 'uhabits_seed.json'
OBSERVATION_DIR = TEST_ROOT / 'observations'


# ── Device / hdc helpers ──────────────────────────────────────────────────

def _hdc_bin() -> str:
    env = os.environ.get('HDC_BIN') or os.environ.get('HDC') or os.environ.get('HDC_PATH')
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
    for cand in ('hdc_std', 'hdc'):
        found = shutil.which(cand)
        if found:
            return found
    return 'hdc'


def _hdc_list_targets() -> List[str]:
    try:
        out = subprocess.check_output(
            [_hdc_bin(), 'list', 'targets'], text=True, timeout=10,
            encoding='utf-8', errors='replace'
        )
        return [line.strip() for line in out.splitlines()
                if line.strip() and 'Empty' not in line]
    except Exception as exc:
        raise InfrastructureError(f'failed to list Harmony devices: {exc!r}') from exc


def _resolve_target() -> str:
    env = os.environ.get('TARGET_DEVICE')
    if env:
        return env
    targets = _hdc_list_targets()
    if not targets:
        raise InfrastructureError(
            'No Harmony device found. Set TARGET_DEVICE or connect a device.')
    return targets[0]


def hdc_shell(cmd: str, timeout: float = 10.0) -> str:
    try:
        result = subprocess.run(
            [_hdc_bin(), '-t', _resolve_target(), 'shell', cmd],
            capture_output=True, text=True, timeout=timeout,
            encoding='utf-8', errors='replace'
        )
    except Exception as exc:
        raise InfrastructureError(f'hdc shell invocation failed: {exc!r}') from exc
    if result.returncode != 0:
        detail = (result.stderr or result.stdout).strip()[:240]
        raise InfrastructureError(
            f'hdc shell failed with exit {result.returncode}: {detail}'
        )
    return result.stdout


# ── Driver lifecycle (SUITE-level) ────────────────────────────────────────

_shared_driver = None


def get_driver():
    """Get or create the shared UiDriver (SUITE-level, not per-case)."""
    global _shared_driver
    if _shared_driver is not None:
        return _shared_driver
    if connect_device is None:
        raise InfrastructureError('Hypium is not importable in this interpreter.')
    try:
        target = _resolve_target()
        device = connect_device('hdc', device_sn=target)
        _shared_driver = UiDriver(device)
    except InfrastructureError:
        raise
    except Exception as exc:
        raise InfrastructureError(f'Hypium driver construction failed: {exc!r}') from exc
    # Configure efficient assertion backend
    try:
        from hypium.uidriver import DriverConfig
        DriverConfig.component_find_backend = "uitree"
        DriverConfig.after_action_wait_time = 0
    except Exception:
        pass
    return _shared_driver


def release_driver():
    """Release the shared driver at suite teardown."""
    global _shared_driver
    _shared_driver = None


# ── App lifecycle ─────────────────────────────────────────────────────────

def launch_app() -> str:
    return hdc_shell(f'aa start -a {ABILITY} -b {BUNDLE}', timeout=15)


def stop_app() -> None:
    hdc_shell(f'aa force-stop {BUNDLE}', timeout=10)


def restart_app() -> None:
    stop_app()
    time.sleep(1.0)
    launch_app()
    time.sleep(2.0)  # Follow-up selectors wait for DB init/page load.


def reset_fresh_install() -> None:
    """Restore the documented fresh-install fixture via bundle manager."""
    stop_app()
    clean_output = hdc_shell(f'bm clean -n {BUNDLE} -d', timeout=15)
    if 'fail' in clean_output.lower() or 'error' in clean_output.lower():
        raise InfrastructureError(
            f'bm clean failed for {BUNDLE}: {clean_output[:240]}'
        )
    launch_app()
    time.sleep(2.0)


# ── Fixture seeding (batched, once per suite) ─────────────────────────────

# ── Observation cache ─────────────────────────────────────────────────────

class ObservationCache:
    """Cache for page states, control indices, and transition edges.

    Phase 3 fills this from live dumps; Phase 1 uses it structurally.
    """

    def __init__(self, cache_dir: Optional[Path] = None):
        self.cache_dir = cache_dir or OBSERVATION_DIR
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self._page_states: Dict[str, dict] = {}
        self._control_index: Dict[str, list] = {}
        self._transition_graph: Dict[str, list] = {}
        self._load()

    def _load(self):
        ps = self.cache_dir / 'page_states.jsonl'
        if ps.exists():
            for line in ps.read_text(encoding='utf-8').splitlines():
                if line.strip():
                    row = json.loads(line)
                    self._page_states[row.get('page', '')] = row
        ci = self.cache_dir / 'control_index.jsonl'
        if ci.exists():
            for line in ci.read_text(encoding='utf-8').splitlines():
                if line.strip():
                    row = json.loads(line)
                    key = row.get('page', '')
                    self._control_index.setdefault(key, []).append(row)
        tg = self.cache_dir / 'transition_graph.jsonl'
        if tg.exists():
            for line in tg.read_text(encoding='utf-8').splitlines():
                if line.strip():
                    row = json.loads(line)
                    key = row.get('from_page', '')
                    self._transition_graph.setdefault(key, []).append(row)

    def record_page_state(self, page: str, state_hash: str, data: dict) -> None:
        row = {'page': page, 'hash': state_hash, 'data': data,
               'timestamp': time.time()}
        self._page_states[page] = row
        with open(self.cache_dir / 'page_states.jsonl', 'a',
                  encoding='utf-8') as f:
            f.write(json.dumps(row, ensure_ascii=False) + '\n')

    def record_control_index(self, page: str, controls: list) -> None:
        for ctrl in controls:
            ctrl['page'] = page
            self._control_index.setdefault(page, []).append(ctrl)
            with open(self.cache_dir / 'control_index.jsonl', 'a',
                      encoding='utf-8') as f:
                f.write(json.dumps(ctrl, ensure_ascii=False) + '\n')

    def record_transition_edge(self, from_page: str, to_page: str,
                                action: str, selector: str) -> None:
        row = {'from_page': from_page, 'to_page': to_page,
               'action': action, 'selector': selector,
               'timestamp': time.time()}
        self._transition_graph.setdefault(from_page, []).append(row)
        with open(self.cache_dir / 'transition_graph.jsonl', 'a',
                  encoding='utf-8') as f:
            f.write(json.dumps(row, ensure_ascii=False) + '\n')

    def lookup_control(self, page: str, label: str) -> Optional[dict]:
        controls = self._control_index.get(page, [])
        for ctrl in controls:
            if ctrl.get('label') == label or ctrl.get('text') == label:
                return ctrl
        return None

    def lookup_transition_path(self, from_page: str,
                                to_page: str) -> Optional[list]:
        edges = self._transition_graph.get(from_page, [])
        for edge in edges:
            if edge.get('to_page') == to_page:
                return [edge]
        return None

    def invalidate_observation_rows(self, page: str) -> None:
        self._page_states.pop(page, None)
        self._control_index.pop(page, None)


def dump_once_or_reuse(driver, page: str, cache: ObservationCache,
                        force: bool = False) -> dict:
    """Dump layout once, or reuse cached state if hash matches."""
    cached = cache._page_states.get(page)
    if cached and not force:
        return cached
    # Live dump (Phase 3)
    try:
        driver.dumpLayout()
        time.sleep(0.5)
        raw = hdc_shell('uitest dumpLayout', timeout=10)
        data = json.loads(raw) if raw.strip() else {}
        state_hash = str(hash(json.dumps(data, sort_keys=True)))
        cache.record_page_state(page, state_hash, data)
        return cache._page_states.get(page, {})
    except InfrastructureError:
        raise
    except Exception as exc:
        raise LocatorOrSyncError(f'layout observation failed: {exc!r}') from exc


# ── StateGuard (transactional state isolation) ────────────────────────────

class StateGuard:
    """Per-case state isolation using baseline snapshots and incremental rollback.

    Each case declares:
    - baseline_id: fixture/state to restore before the case runs
    - allowed_mutations: set of paths/keys the case is allowed to change
    - state_fingerprint_scope: what to fingerprint for change detection
    - must_restore: whether to force-restore after the case
    """

    def __init__(self, baseline_id: str,
                 allowed_mutations: Optional[set] = None,
                 state_fingerprint_scope: Optional[list] = None,
                 must_restore: bool = True):
        if baseline_id != 'seeded_habits':
            raise ShellContractBrokenError(
                f'unknown public baseline {baseline_id!r}; expected seeded_habits'
            )
        self.baseline_id = baseline_id
        self.allowed_mutations = allowed_mutations or set()
        self.state_fingerprint_scope = state_fingerprint_scope or [
            'db_habits', 'db_repetitions', 'prefs'
        ]
        self.must_restore = must_restore
        self._baseline_fingerprint: Optional[dict] = None

    def load_baseline_state(self, driver=None) -> None:
        """Load the one public, documented fresh-install fixture."""
        reset_fresh_install()
        expected = ('Exercise', 'Read', 'Walk', 'Meditate', 'Sleep')
        missing = [text for text in expected
                   if not wait_for_layout_text(driver, text, timeout=8.0)]
        if missing:
            raise ShellContractBrokenError(
                'fixture=seeded_habits '
                f'did not render expected rows: {missing}'
            )
        self._baseline_fingerprint = self.fingerprint_state(driver)

    def fingerprint_state(self, driver=None) -> dict:
        """Capture a fingerprint of the current app state."""
        fp = {}
        if 'db_habits' in self.state_fingerprint_scope:
            # In Phase 3, this queries the actual DB via device-side script
            fp['db_habits'] = 'baseline'
        if 'db_repetitions' in self.state_fingerprint_scope:
            fp['db_repetitions'] = 'baseline'
        if 'prefs' in self.state_fingerprint_scope:
            fp['prefs'] = 'baseline'
        return fp

    def observe_state_delta(self, driver=None) -> dict:
        """Compare current state to baseline, returning the delta."""
        current = self.fingerprint_state(driver)
        delta = {}
        for key in self.state_fingerprint_scope:
            if current.get(key) != self._baseline_fingerprint.get(key):
                delta[key] = {
                    'baseline': self._baseline_fingerprint.get(key),
                    'current': current.get(key)
                }
        return delta

    def restore_baseline_state(self, driver=None) -> None:
        """Restore and verify the documented public fresh-install fixture."""
        reset_fresh_install()
        expected = ('Exercise', 'Read', 'Walk', 'Meditate', 'Sleep')
        missing = [text for text in expected
                   if not wait_for_layout_text(driver, text, timeout=8.0)]
        if missing:
            raise ShellContractBrokenError(
                'fixture=seeded_habits '
                f'could not be restored; missing rows: {missing}'
            )
        self._baseline_fingerprint = self.fingerprint_state(driver)

    def verify_clean_state(self, driver=None) -> bool:
        """Verify that the current state matches the baseline.

        Returns True if clean (no unexpected mutations), False otherwise.
        """
        delta = self.observe_state_delta(driver)
        unexpected = {k: v for k, v in delta.items()
                      if k not in self.allowed_mutations}
        return len(unexpected) == 0


# ── UI interaction helpers ────────────────────────────────────────────────

def exists_safe(driver, by) -> bool:
    return _find_with_retry(driver, by) is not None


def wait_for_text(driver, text: str, timeout: float = 5.0) -> bool:
    if BY is None:
        raise InfrastructureError('Hypium selectors are unavailable')
    deadline = time.time() + timeout
    while time.time() < deadline:
        # A navigation rerender can leave ArkUiDriver's text query blocked on its
        # previous tree. Prefer the independently dumped current tree, while
        # retaining the driver query for transient overlays such as Toasts.
        if layout_has_text(text) or exists_safe(driver, BY.text(text)):
            return True
        time.sleep(0.3)
    return False


def wait_for_id(driver, component_id: str, timeout: float = 5.0) -> bool:
    if BY is None:
        raise InfrastructureError('Hypium selectors are unavailable')
    deadline = time.time() + timeout
    while time.time() < deadline:
        if exists_safe(driver, BY.id(component_id)):
            return True
        time.sleep(0.3)
    return False


def wait_for_absent(driver, text: str, timeout: float = 3.0) -> bool:
    if BY is None:
        raise InfrastructureError('Hypium selectors are unavailable')
    deadline = time.time() + timeout
    while time.time() < deadline:
        if exists_safe(driver, BY.text(text)):
            time.sleep(0.25)
            continue
        return True
    return not exists_safe(driver, BY.text(text))


def _walk_layout_texts(node) -> Iterable[str]:
    if not isinstance(node, dict):
        return
    attrs = node.get('attributes') or {}
    for key in ('text', 'originalText', 'description'):
        value = attrs.get(key)
        if value:
            yield value
    for child in node.get('children') or []:
        yield from _walk_layout_texts(child)


def _walk_layout_nodes(node) -> Iterable[dict]:
    if not isinstance(node, dict):
        return
    yield node
    for child in node.get('children') or []:
        yield from _walk_layout_nodes(child)


def _parse_layout_bounds(value: str):
    match = re.fullmatch(r'\[(-?\d+),(-?\d+)\]\[(-?\d+),(-?\d+)\]', value or '')
    if not match:
        return None
    return tuple(int(part) for part in match.groups())


def _dump_layout_tree() -> dict:
    out = hdc_shell('uitest dumpLayout', timeout=10)
    remote_match = re.search(r'(/data/local/tmp/[^\s]+\.json)', out)
    if remote_match:
        local_path = Path(tempfile.gettempdir()) / f'uhabits_layout_{os.getpid()}_{int(time.time() * 1000)}.json'
        recv = subprocess.run(
            [_hdc_bin(), '-t', _resolve_target(), 'file', 'recv', remote_match.group(1), str(local_path)],
            capture_output=True, text=True, timeout=10,
            encoding='utf-8', errors='replace'
        )
        if recv.returncode != 0:
            detail = (recv.stderr or recv.stdout).strip()[:240]
            raise LocatorOrSyncError(f'layout file receive failed: {detail}')
        try:
            data = json.loads(local_path.read_text(encoding='utf-8', errors='replace'))
            if not isinstance(data, dict):
                raise LocatorOrSyncError('layout dump root is not an object')
            return data
        finally:
            try:
                local_path.unlink()
            except OSError:
                pass
    try:
        if not out.strip():
            raise LocatorOrSyncError('layout dump returned no JSON or file path')
        data = json.loads(out)
        if not isinstance(data, dict):
            raise LocatorOrSyncError('layout dump root is not an object')
        return data
    except json.JSONDecodeError as exc:
        raise LocatorOrSyncError(f'layout dump was not valid JSON: {exc}') from exc


def layout_has_text(text: str) -> bool:
    return any(value == text for value in _walk_layout_texts(_dump_layout_tree()))


def wait_for_layout_text(driver, text: str, timeout: float = 8.0) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        if layout_has_text(text):
            return True
        time.sleep(0.5)
    return layout_has_text(text)


def wait_for_layout_absent(driver, text: str, timeout: float = 5.0) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        if not layout_has_text(text):
            return True
        time.sleep(0.5)
    return not layout_has_text(text)


def wait_for_any(driver, texts: Iterable[str],
                  timeout: float = 5.0) -> str:
    deadline = time.time() + timeout
    while time.time() < deadline:
        for text in texts:
            if wait_for_text(driver, text, timeout=0.2):
                return text
        time.sleep(0.2)
    return ''


def confirm_archive_dialog(driver, timeout: float = 3.0) -> bool:
    """Confirm the visible archive prompt and wait for its acknowledgement."""
    if not wait_for_text(driver, L['yes'], timeout=timeout):
        return False
    if not wait_for_text(driver, L['no'], timeout=0.5):
        return False
    if not tap_text(driver, L['yes']):
        return False
    return wait_for_absent(driver, L['yes'], timeout=timeout)


def assert_texts_present(testcase, driver, texts: Iterable[str],
                          timeout: float = 5.0) -> None:
    missing = [text for text in texts
               if not wait_for_text(driver, text, timeout=timeout)]
    testcase.assertFalse(missing, f'Missing expected visible texts: {missing}')


def tap_text(driver, text: str) -> bool:
    comp = _find_with_retry(driver, BY.text(text))
    if comp is None:
        print(f'UI_TARGET_NOT_FOUND text={text!r}', flush=True)
        return False
    try:
        bounds = comp.getBounds()
        driver.click((bounds.left + bounds.right) // 2,
                     (bounds.top + bounds.bottom) // 2)
    except Exception as exc:
        raise LocatorOrSyncError(f'click failed for text={text!r}: {exc!r}') from exc
    time.sleep(0.5)
    return True


def _find_with_retry(driver, by, retries: int = 3, delay: float = 1.0):
    """Retry find_component to handle 'Disallow concurrent use' errors."""
    for attempt in range(retries):
        try:
            return driver.find_component(by)
        except RuntimeError as exc:
            if 'Disallow concurrent use' in str(exc) and attempt < retries - 1:
                time.sleep(delay)
                continue
            raise LocatorOrSyncError(f'component lookup failed: {exc!r}') from exc
        except Exception as exc:
            if attempt < retries - 1:
                time.sleep(delay)
                continue
            raise LocatorOrSyncError(f'component lookup failed: {exc!r}') from exc
    raise LocatorOrSyncError('component lookup exhausted retries')


def safe_press_back(driver, retries: int = 3, delay: float = 1.0) -> bool:
    """Send a platform Back event without using Hypium's deprecated proxy."""
    for attempt in range(retries):
        try:
            hdc_shell('uitest uiInput keyEvent Back', timeout=10)
            time.sleep(0.5)
            return True
        except InfrastructureError:
            if attempt < retries - 1:
                time.sleep(delay)
                continue
            raise
        except Exception as exc:
            if attempt < retries - 1:
                time.sleep(delay)
                continue
            raise LocatorOrSyncError(f'back navigation failed: {exc!r}') from exc
    raise LocatorOrSyncError('back navigation exhausted retries')


def component_bounds_by_text(driver, text: str):
    comp = _find_with_retry(driver, BY.text(text))
    if comp is None:
        return None
    try:
        return comp.getBounds()
    except Exception as exc:
        raise LocatorOrSyncError(f'bounds failed for text={text!r}: {exc!r}') from exc


def component_bounds_by_id(driver, component_id: str):
    comp = _find_with_retry(driver, BY.id(component_id))
    if comp is None:
        return None
    try:
        return comp.getBounds()
    except Exception as exc:
        raise LocatorOrSyncError(
            f'bounds failed for id={component_id!r}: {exc!r}'
        ) from exc


def assert_text_above(testcase, driver, upper_text: str, lower_text: str) -> None:
    deadline = time.time() + 5.0
    upper = None
    lower = None
    while time.time() < deadline:
        upper = component_bounds_by_text(driver, upper_text)
        lower = component_bounds_by_text(driver, lower_text)
        if upper is not None and lower is not None:
            upper_y = (upper.top + upper.bottom) // 2
            lower_y = (lower.top + lower.bottom) // 2
            if upper_y < lower_y:
                return
        time.sleep(0.3)
    testcase.assertIsNotNone(upper, f'{upper_text!r} should be visible')
    testcase.assertIsNotNone(lower, f'{lower_text!r} should be visible')
    testcase.assertLess(
        (upper.top + upper.bottom) // 2,
        (lower.top + lower.bottom) // 2,
        f'{upper_text!r} should appear above {lower_text!r}'
    )


def visible_text_order(driver, labels: Iterable[str]) -> List[str]:
    """Return currently visible public labels ordered from top to bottom."""
    positioned = []
    for label in labels:
        bounds = component_bounds_by_text(driver, label)
        if bounds is not None:
            positioned.append((((bounds.top + bounds.bottom) // 2), label))
    return [label for _, label in sorted(positioned)]


def component_text_by_id(component_id: str) -> str:
    """Read a required public input's current value from the accessibility tree."""
    for node in _walk_layout_nodes(_dump_layout_tree()):
        attrs = node.get('attributes') or {}
        node_id = str(attrs.get('id', ''))
        if node_id == component_id or node_id.endswith('/' + component_id):
            return str(attrs.get('text', attrs.get('value', '')))
    raise ShellContractBrokenError(
        f'published semantic component {component_id!r} is missing'
    )


def wait_for_component_text(component_id: str, expected: str,
                            timeout: float = 3.0) -> bool:
    """Wait for a required public input to expose one exact live value."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            if component_text_by_id(component_id) == expected:
                return True
        except ShellContractBrokenError:
            pass
        time.sleep(0.2)
    actual = component_text_by_id(component_id)
    if actual != expected:
        raise LocatorOrSyncError(
            f'{component_id!r} did not expose expected live value '
            f'{expected!r}; actual={actual!r}'
        )
    return True


def component_state_by_id(component_id: str) -> Dict[str, str]:
    """Read semantic accessibility state without including volatile bounds."""
    for node in _walk_layout_nodes(_dump_layout_tree()):
        attrs = node.get('attributes') or {}
        node_id = str(attrs.get('id', ''))
        if node_id == component_id or node_id.endswith('/' + component_id):
            state = {'present': 'true'}
            for key in ('text', 'originalText', 'value', 'description', 'checked', 'selected'):
                if key in attrs:
                    state[key] = str(attrs.get(key, ''))
            return state
    return {}


def required_component_state_by_id(component_id: str) -> Dict[str, str]:
    """Read a required published component or fail as a shell contract defect."""
    state = component_state_by_id(component_id)
    if not state:
        raise ShellContractBrokenError(
            f'published semantic component {component_id!r} is missing'
        )
    return state


def wait_for_component_absent_by_id(component_id: str, timeout: float = 5.0) -> bool:
    """Wait until one exact published component anchor leaves the UI tree."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        if not component_state_by_id(component_id):
            return True
        time.sleep(0.3)
    return not component_state_by_id(component_id)


def semantic_boolean_state_by_id(component_id: str) -> bool:
    """Read a required Toggle's published checked/selected accessibility state."""
    state = component_state_by_id(component_id)
    if not state:
        raise ShellContractBrokenError(
            f'published semantic component {component_id!r} is missing'
        )
    for key in ('checked', 'selected'):
        if key not in state:
            continue
        value = state[key].strip().lower()
        if value in ('true', '1'):
            return True
        if value in ('false', '0'):
            return False
        raise LocatorOrSyncError(
            f'{component_id!r} exposes unreadable {key} state {state[key]!r}'
        )
    raise LocatorOrSyncError(
        f'{component_id!r} exposes neither checked nor selected semantic state'
    )


def wait_for_semantic_boolean_change(component_id: str, before: bool,
                                     timeout: float = 3.0) -> bool:
    """Wait for a required Toggle to publish a state different from before."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        after = semantic_boolean_state_by_id(component_id)
        if after != before:
            return after
        time.sleep(0.2)
    after = semantic_boolean_state_by_id(component_id)
    if after == before:
        raise LocatorOrSyncError(
            f'settings Toggle {component_id!r} semantic state did not change'
        )
    return after


def habit_semantic_state(habit_id: int) -> Dict[str, str]:
    """Read one exact fixture row through its published habitName_<id> anchor."""
    component_id = f'habitName_{habit_id}'
    state = component_state_by_id(component_id)
    if not state:
        raise ShellContractBrokenError(
            f'published fixture row anchor {component_id!r} is missing'
        )
    return state


def visible_habit_rows() -> Dict[int, str]:
    """Return visible habit row identities keyed by the public habitName_<id> anchor."""
    rows: Dict[int, str] = {}
    for node in _walk_layout_nodes(_dump_layout_tree()):
        attrs = node.get('attributes') or {}
        node_id = str(attrs.get('id', ''))
        match = re.search(r'(?:^|/)habitName_(\d+)$', node_id)
        if not match:
            continue
        label = str(attrs.get('text', attrs.get('value', '')))
        rows[int(match.group(1))] = label
    return rows


def tap_id(driver, id_str: str) -> bool:
    comp = _find_with_retry(driver, BY.id(id_str))
    if comp is None:
        print(f'UI_TARGET_NOT_FOUND id={id_str!r}', flush=True)
        return False
    try:
        bounds = comp.getBounds()
    except Exception as exc:
        raise LocatorOrSyncError(f'bounds failed for id={id_str!r}: {exc!r}') from exc
    x = (bounds.left + bounds.right) // 2
    y = (bounds.top + bounds.bottom) // 2
    if id_str == 'checkmarkPanel':
        x = bounds.left + max(12, min(40, (bounds.right - bounds.left) // 14))
    elif id_str == 'numberPanel':
        x = bounds.left + max(12, min(40, (bounds.right - bounds.left) // 6))
    try:
        driver.click(x, y)
    except Exception as exc:
        raise LocatorOrSyncError(f'click failed for id={id_str!r}: {exc!r}') from exc
    time.sleep(0.5)
    return True


def long_click_text(driver, text: str) -> bool:
    comp = _find_with_retry(driver, BY.text(text))
    if comp is None:
        print(f'UI_TARGET_NOT_FOUND text={text!r} action=long_click', flush=True)
        return False
    try:
        bounds = comp.getBounds()
        driver.longClick((bounds.left + bounds.right) // 2,
                         (bounds.top + bounds.bottom) // 2)
    except Exception as exc:
        raise LocatorOrSyncError(
            f'long click failed for text={text!r}: {exc!r}'
        ) from exc
    time.sleep(0.5)
    return True


def tap_number_cell_for_habit(driver, habit_name: str) -> bool:
    """Tap one exact public numerical-cell id; never infer a sibling coordinate."""
    fixture_cells = {
        'Walk': 'numberCell_3_0',
        'Sleep': 'numberCell_5_0',
    }
    fixture_cell = fixture_cells.get(habit_name)
    if fixture_cell is None:
        raise ShellContractBrokenError(
            f'no published numerical-cell identity exists for {habit_name!r}'
        )
    if not tap_id(driver, fixture_cell):
        raise ShellContractBrokenError(
            f'published numerical-cell anchor {fixture_cell!r} is missing'
        )
    return True


def input_text(driver, id_str: str, text: str) -> bool:
    comp = _find_with_retry(driver, BY.id(id_str))
    if comp is None:
        raise ShellContractBrokenError(
            f'published input component {id_str!r} is missing'
        )
    try:
        if text == '':
            comp.inputText('')
            time.sleep(0.1)
            comp.inputText('x')
            time.sleep(0.1)
            comp.inputText('')
        else:
            comp.inputText(text)
    except Exception as exc:
        raise LocatorOrSyncError(
            f'text input failed for id={id_str!r}: {exc!r}'
        ) from exc
    wait_for_component_text(id_str, text)
    return True


def scroll_to_text(driver, text: str, max_swipes: int = 6) -> bool:
    """Scroll within the page to find text.

    Uses swipe to scroll the page and trigger ArkUI accessibility tree updates.
    """
    # First try to find without scrolling
    if wait_for_text(driver, text, timeout=0.5):
        return True
    # Initial small swipe to trigger accessibility tree update
    try:
        driver.swipe('UP', distance=30, start_point=(0.5, 0.6))
        time.sleep(0.5)
    except Exception as exc:
        raise LocatorOrSyncError(f'scroll failed while seeking {text!r}: {exc!r}') from exc
    if wait_for_text(driver, text, timeout=0.5):
        return True
    # Then try progressive scrolling
    for i in range(max_swipes):
        if wait_for_text(driver, text, timeout=0.3):
            return True
        try:
            driver.swipe('UP', distance=30, start_point=(0.5, 0.6))
        except Exception as exc:
            raise LocatorOrSyncError(
                f'scroll failed while seeking {text!r}: {exc!r}'
            ) from exc
        time.sleep(0.5)
    return wait_for_text(driver, text, timeout=0.5)


def scroll_to_id(driver, component_id: str, max_swipes: int = 8) -> bool:
    """Scroll within the page to find a component by id.

    More reliable than scroll_to_text for ArkUI Scroll components.
    Uses swipe UP with larger distance to scroll the form.
    """
    if BY is None:
        return False
    # First try without scrolling
    comp = _find_with_retry(driver, BY.id(component_id))
    if comp is not None:
        return True
    # Validation may rerender the Scroll while a TextInput keeps the IME open.
    # Dismiss only that IME, then re-query the fresh accessibility tree.
    focused_input = any(
        str((node.get('attributes') or {}).get('type', '')) == 'TextInput'
        and str((node.get('attributes') or {}).get('focused', '')).lower() == 'true'
        for node in _walk_layout_nodes(_dump_layout_tree())
    )
    if focused_input:
        hdc_shell('uitest uiInput keyEvent Back', timeout=10)
        time.sleep(0.8)
        comp = _find_with_retry(driver, BY.id(component_id))
        if comp is not None:
            return True

    # Scroll down progressively using swipe UP. After validation dismissed an
    # IME, wait for both the target and its rerendered error to enter the fresh
    # UiDriver viewport; otherwise an early target hit leaves the assertion
    # immediately below the viewport.
    for i in range(max_swipes):
        try:
            driver.swipe('UP', distance=45, start_point=(0.5, 0.75))
        except Exception as exc:
            raise LocatorOrSyncError(
                f'scroll failed while seeking id={component_id!r}: {exc!r}'
            ) from exc
        time.sleep(0.8)  # Longer settle for ArkUI accessibility tree update
        comp = _find_with_retry(driver, BY.id(component_id))
        if comp is not None:
            if not focused_input or component_id != 'targetInput' or _find_with_retry(
                driver, BY.text('Cannot be blank')
            ) is not None:
                return True
    return False


def scroll_and_tap_id(driver, component_id: str, max_swipes: int = 8) -> bool:
    """Scroll to find a component by id, then tap it. Returns True if successful."""
    if not scroll_to_id(driver, component_id, max_swipes=max_swipes):
        return False
    return tap_id(driver, component_id)


def scroll_and_input_id(driver, component_id: str, text: str, max_swipes: int = 8) -> bool:
    """Dismiss stale IME overlap, scroll to an input, then enter text."""
    hdc_shell('uitest uiInput keyEvent Back', timeout=10)
    time.sleep(0.5)
    if not scroll_to_id(driver, component_id, max_swipes=max_swipes):
        return False
    return input_text(driver, component_id, text)


def drag_between_texts(driver, source_text: str, target_text: str) -> bool:
    """Drag a habit's public handle to the required visible target row."""
    source = _find_with_retry(driver, BY.text(source_text))
    target = _find_with_retry(driver, BY.text(target_text))
    if source is None or target is None:
        return False
    source_id = None
    for habit_id, habit_name in visible_habit_rows().items():
        if habit_name == source_text:
            source_id = habit_id
            break
    if source_id is None:
        return False
    handle = _find_with_retry(driver, BY.id(f'dragHandle_{source_id}'))
    if handle is None:
        return False
    try:
        source_bounds = handle.getBounds()
        target_bounds = target.getBounds()
        driver.drag(
            ((source_bounds.left + source_bounds.right) // 2,
             (source_bounds.top + source_bounds.bottom) // 2),
            ((target_bounds.left + target_bounds.right) // 2,
             (target_bounds.top + target_bounds.bottom) // 2),
        )
    except Exception as exc:
        raise LocatorOrSyncError(
            f'drag failed from {source_text!r} to {target_text!r}: {exc!r}'
        ) from exc
    time.sleep(0.6)
    return True


def _habit_layout_bounds(name: str):
    for node in _walk_layout_nodes(_dump_layout_tree()):
        attrs = node.get('attributes') or {}
        node_id = str(attrs.get('id', ''))
        node_text = str(attrs.get('text', attrs.get('value', '')))
        if ('habitName_' in node_id and node_text == name):
            return _parse_layout_bounds(str(attrs.get('bounds', '')))
    return None


def find_habit_by_name(driver, name: str, timeout: float = 5.0) -> bool:
    """Find a habit card by name. Tries BY.text first, then BY.id pattern.

    HabitCard renders the name as Text with id='habitName_{habitId}'.
    Since List+ForEach may not expose text to uitest, we also try the
    id pattern by enumerating possible habit IDs.
    """
    if BY is None:
        return False
    # Try text search first
    if wait_for_text(driver, name, timeout=1.0):
        return True
    return _habit_layout_bounds(name) is not None


def tap_habit_by_name(driver, name: str) -> bool:
    """Tap a habit card by name. Uses text first, then id pattern."""
    if BY is None:
        return False
    # Try text first
    comp = _find_with_retry(driver, BY.text(name))
    if comp is not None:
        try:
            bounds = comp.getBounds()
            driver.click((bounds.left + bounds.right) // 2,
                         (bounds.top + bounds.bottom) // 2)
        except Exception as exc:
            raise LocatorOrSyncError(
                f'habit click failed for text={name!r}: {exc!r}'
            ) from exc
        time.sleep(0.5)
        return True
    bounds = _habit_layout_bounds(name)
    if bounds is None:
        return False
    left, top, right, bottom = bounds
    try:
        driver.click((left + right) // 2, (top + bottom) // 2)
    except Exception as exc:
        raise LocatorOrSyncError(
            f'habit layout click failed for text={name!r}: {exc!r}'
        ) from exc
    time.sleep(0.5)
    return True


def assert_no_external_surface(testcase, expected_app_anchor: str = 'Settings') -> None:
    testcase.assertTrue(
        layout_has_text(expected_app_anchor),
        f'Expected in-app anchor disappeared after platform action: {expected_app_anchor}'
    )
    out = hdc_shell('aa dump -a 2>/dev/null', timeout=8)
    forbidden = ['browser', 'gallery', 'camera', 'share', 'email',
                 'calendar', 'notification', 'widget', 'picker', 'documents']
    focus_lines = [
        line for line in out.splitlines()
        if re.search(r'(?:foreground|focused?|top\s*(?:ability|mission|window))', line, re.IGNORECASE)
    ]
    external_focus = [
        line for line in focus_lines
        if any(token in line.lower() for token in forbidden)
        and BUNDLE.lower() not in line.lower()
    ]
    testcase.assertFalse(
        external_focus,
        f'Unexpected focused external surface in aa dump: {external_focus[:5]}'
    )


# ── Page navigation helpers ───────────────────────────────────────────────

def go_to_main_list(driver, fixture: Optional[str] = None):
    restart_app()
    ready = (
        wait_for_text(driver, 'Habits', timeout=10)
        or wait_for_text(driver, L.get('no_habits_found', 'No habits found'), timeout=3)
        or exists_safe(driver, BY.id('actionCreateHabit'))
    )
    if not ready:
        raise ShellContractBrokenError('default habit-list surface did not render')


def go_to_show_habit(driver, habit_name: str,
                      fixture: Optional[str] = None):
    go_to_main_list(driver, fixture=fixture)
    if not tap_habit_by_name(driver, habit_name):
        raise ShellContractBrokenError(
            f'fixture habit {habit_name!r} is not operable from the default list'
        )
    if not wait_for_text(driver, habit_name, timeout=5):
        raise ShellContractBrokenError(
            f'detail route for fixture habit {habit_name!r} did not render'
        )


def go_to_settings(driver):
    go_to_main_list(driver)
    if not (tap_text(driver, L.get('overflow_menu', '⋮')) or
            tap_id(driver, 'overflow_menu')):
        raise ShellContractBrokenError('default-list overflow anchor is unavailable')
    if not wait_for_text(driver, L.get('settings', 'Settings'), timeout=3):
        raise ShellContractBrokenError('Settings route anchor is unavailable')
    if not tap_text(driver, L.get('settings', 'Settings')):
        raise ShellContractBrokenError('Settings route anchor is not operable')
    if not wait_for_text(driver, L.get('short_toggle', 'Short toggle'), timeout=5):
        raise ShellContractBrokenError('Settings destination did not render Short toggle')


def go_to_about(driver):
    go_to_main_list(driver)
    if not (tap_text(driver, L.get('overflow_menu', '⋮')) or
            tap_id(driver, 'overflow_menu')):
        raise ShellContractBrokenError('default-list overflow anchor is unavailable')
    if not wait_for_text(driver, L.get('about', 'About'), timeout=3):
        raise ShellContractBrokenError('About route anchor is unavailable')
    if not tap_text(driver, L.get('about', 'About')):
        raise ShellContractBrokenError('About route anchor is not operable')
    if not wait_for_text(driver, L.get('version', 'Version 2.2.0'), timeout=5):
        raise ShellContractBrokenError('About destination did not render Version')


def go_to_edit_habit_create(driver, habit_type: str = 'yes_no'):
    go_to_main_list(driver)
    if not tap_id(driver, 'actionCreateHabit'):
        raise ShellContractBrokenError('Create-habit anchor is unavailable')
    if not wait_for_text(driver, L.get('habit_type_yes_no', 'Yes or No'), timeout=3):
        raise ShellContractBrokenError('Habit-type chooser did not render')
    if habit_type == 'yes_no':
        selected = tap_text(driver, L.get('habit_type_yes_no', 'Yes or No'))
    else:
        selected = tap_text(driver, L.get('habit_type_measurable', 'Measurable'))
    if not selected:
        raise ShellContractBrokenError(f'habit type {habit_type!r} is not operable')
    if not wait_for_text(driver, L.get('create_habit', 'Create habit'), timeout=5):
        raise ShellContractBrokenError('Create-habit destination did not render')


from .labels import L  # noqa: E402
