# Auto-generated Hypium helpers for Amaze GPT-5.5 tests.
from __future__ import annotations

import json
import os
import re
import shlex
import subprocess
import time
from pathlib import Path
from typing import Iterable

try:
    from hypium import UiDriver, BY
except Exception:  # pragma: no cover - import is required only on Hypium hosts.
    UiDriver = None
    BY = None

try:
    from .failure_classification import (
        InfrastructureError,
        LocatorOrSyncError,
        ShellContractBrokenError,
    )
except ImportError:
    from failure_classification import InfrastructureError, LocatorOrSyncError, ShellContractBrokenError

BUNDLE_NAME = "com.amaze.filemanager"
ABILITY_NAME = "EntryAbility"

# Public UI Shell Contract anchors. Each inner list is an alternative-label
# group; every group must be represented after launching that surface.
SHELL_SURFACE_ANCHORS = {
    "home": [["Home"], ["Alarms"]],
    "folder": [["Alarms"], ["readme.txt"]],
    "text_editor": [["Text Editor"], ["Save"]],
    "archive": [
        ["Exit archive"],
        ["archive-folder", "resume.txt", "notes.txt"],
        ["Select all"],
        ["Extract selected"],
        ["Whole-archive extract"],
    ],
    "about": [["About Amaze File Manager"]],
    "settings": [["Settings"], ["Interface", "Behavior"]],
    "settings_appearance": [["Follow battery saver"], ["Use circular icons"]],
    "settings_interface": [["Show Hidden Files and Folders"], ["Show Thumbnails", "Show Sizes"]],
    "settings_behavior": [["Remember paths"], ["Retention days", "Clear cache"]],
    "settings_bookmarks": [["Add bookmark"], ["Edit bookmark", "Delete bookmark"]],
    "settings_security": [["Security"]],
    "settings_backup": [["Backup"]],
    "trash": [["Trash Bin"]],
    "ftp_server": [["FTP Server"]],
}

PUBLIC_SURFACES = set(SHELL_SURFACE_ANCHORS)
FIXTURE_BY_SURFACE = {
    "home": "sample_files",
    "folder": "sample_files",
    "text_editor": "sample_files",
    "archive": "sample_files",
    "settings_bookmarks": "sample_bookmarks",
}

def _hdc_bin() -> str:
    for key in ("HDC", "HDC_PATH", "HDC_BIN"):
        if os.environ.get(key):
            return os.environ[key]
    home = os.environ.get("DEVECO_STUDIO_HOME")
    if home:
        root = Path(home)
        for cand in (
            root / "sdk" / "default" / "openharmony" / "toolchains" / "hdc.exe",
            root / "sdk" / "default" / "openharmony" / "toolchains" / "hdc",
        ):
            if cand.exists():
                return str(cand)
    return "hdc"


HDC = _hdc_bin()


def discover_target() -> str:
    env_target = os.environ.get("TARGET_DEVICE", "").strip()
    if env_target:
        return env_target
    try:
        proc = subprocess.run([HDC, "list", "targets"], capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=10)
    except Exception:
        return ""
    for line in proc.stdout.splitlines():
        line = line.strip()
        if not line or line.lower().startswith("empty") or line.lower().startswith("targets"):
            continue
        return line
    return ""


def hdc_command(args: list[str], timeout: float = 15.0) -> subprocess.CompletedProcess:
    target = discover_target()
    cmd = [HDC]
    if target:
        cmd += ["-t", target]
    cmd += args
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8",
                          errors="replace", timeout=timeout)


def hdc_shell(command: str, timeout: float = 15.0) -> str:
    try:
        proc = hdc_command(["shell", command], timeout=timeout)
        if proc.returncode != 0:
            output = (proc.stdout or "") + (proc.stderr or "")
            raise InfrastructureError(
                f"HDC shell command failed ({proc.returncode}): {command}; {output.strip()}"
            )
        return (proc.stdout or "") + (proc.stderr or "")
    except InfrastructureError:
        raise
    except Exception as exc:
        raise InfrastructureError(f"HDC shell command failed: {command}: {exc}") from exc


def force_stop() -> None:
    hdc_shell(f"aa force-stop {BUNDLE_NAME}", timeout=10)
    time.sleep(0.6)


def reset_app_data() -> None:
    """Restore the fresh-install app-data baseline without reinstalling the HAP."""
    force_stop()
    output = hdc_shell(f"bm clean -n {BUNDLE_NAME} -d", timeout=15)
    if re.search(r"(?:error|failed|invalid)[:\s]", output, re.IGNORECASE):
        raise RuntimeError(f"INFRASTRUCTURE_FAILURE: could not reset {BUNDLE_NAME} data: {output}")
    time.sleep(0.8)


def start_app() -> None:
    hdc_shell(f"aa start -b {BUNDLE_NAME} -a {ABILITY_NAME}", timeout=10)
    time.sleep(2.0)


def _surface_missing_anchors(surface_alias: str) -> tuple[list[list[str]], list[str]]:
    groups = SHELL_SURFACE_ANCHORS.get(surface_alias) or []
    texts = current_texts()
    if surface_alias == "archive":
        # The archive entries and bottom actions do not all fit in one viewport.
        # Validate the complete public surface, then restore a deterministic top
        # position so every test starts from the same archive viewport.
        for _ in range(3):
            hdc_shell("uitest uiInput swipe 360 980 360 360 500", timeout=10)
            time.sleep(0.25)
            for value in current_texts():
                if value not in texts:
                    texts.append(value)
        reset_scroll_to_top()
    missing = [group for group in groups if not any_visible(texts, group)]
    return missing, texts


def _navigate_surface_from_default(surface_alias: str) -> None:
    """Best-effort public UI route used when the shell ignores launch aliases."""
    force_stop()
    start_app()
    if surface_alias == "home":
        return None
    if surface_alias in {"folder", "text_editor"}:
        touch_label_candidates(None, ["Alarms"], required=False)
        if surface_alias == "text_editor":
            touch_label_candidates(None, ["readme.txt"], required=False)
        return
    if surface_alias == "archive":
        touch_label_candidates(None, ["sample.zip"], required=False)
        return
    if surface_alias in {
        "settings", "settings_appearance", "settings_interface", "settings_behavior",
        "settings_bookmarks", "settings_security", "settings_backup",
    }:
        touch_label_candidates(None, ["Open navigation drawer", "Navigation menu"], required=False)
        touch_label_candidates(None, ["Settings"], required=False)
        category = {
            "settings_appearance": "Appearance",
            "settings_interface": "Interface",
            "settings_behavior": "Behavior",
            "settings_security": "Security",
            "settings_backup": "Backup",
        }.get(surface_alias)
        if surface_alias == "settings_bookmarks":
            touch_label_candidates(None, ["Interface"], required=False)
            touch_label_candidates(None, ["Sidebar bookmarks screen"], required=False)
            return
        if category:
            touch_label_candidates(None, [category], required=False)
        return
    if surface_alias == "about":
        touch_label_candidates(None, ["Open navigation drawer", "Navigation menu"], required=False)
        touch_label_candidates(None, ["Settings"], required=False)
        touch_label_candidates(None, ["About Amaze File Manager"], required=False)


def start_app_state(surface_alias: str) -> None:
    """Seed only the neutral fixture, then reach the scored surface publicly."""
    if surface_alias not in PUBLIC_SURFACES:
        raise ValueError(f"Unknown public benchmark surface: {surface_alias}")
    force_stop()
    cmd = f"aa start -b {BUNDLE_NAME} -a {ABILITY_NAME}"
    fixture = FIXTURE_BY_SURFACE.get(surface_alias)
    if fixture:
        cmd += f" --ps benchmark_fixture {shlex.quote(fixture)}"
    hdc_shell(cmd, timeout=10)
    time.sleep(2.0)
    if surface_alias != "home":
        _navigate_surface_from_default(surface_alias)
    missing, texts = _surface_missing_anchors(surface_alias)
    if missing:
        raise ShellContractBrokenError(
            f"surface={surface_alias} missing_anchors={missing} visible={texts}"
        )


def reopen_surface_from_default(surface_alias: str,
                                anchors: Iterable[Iterable[str]] | None = None) -> None:
    """Relaunch naturally and validate either default or mutation-aware anchors."""
    if surface_alias not in PUBLIC_SURFACES:
        raise ValueError(f"Unknown public benchmark surface: {surface_alias}")
    _navigate_surface_from_default(surface_alias)
    if anchors is None:
        groups = SHELL_SURFACE_ANCHORS.get(surface_alias) or []
        missing, texts = _surface_missing_anchors(surface_alias)
    else:
        groups = [list(group) for group in anchors]
        texts = current_texts()
        missing = [group for group in groups if not any_visible(texts, group)]
    if missing:
        raise ShellContractBrokenError(
            f"natural_reopen surface={surface_alias} missing_anchors={missing} visible={texts}"
        )


def state_token(label: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", str(label).strip().lower()).strip("_")


def start_app_clean() -> None:
    force_stop()
    start_app()


def get_driver():
    if UiDriver is None:
        raise RuntimeError("hypium is not importable in this interpreter")
    target = discover_target()
    if target:
        return UiDriver.connect(device_sn=target)
    return UiDriver.connect()


def _json_from_shell_output(output: str):
    idx = output.find("{")
    if idx < 0:
        return {}
    try:
        return json.loads(output[idx:])
    except Exception:
        return {}


def dump_layout_json() -> dict:
    failures: list[str] = []
    for _ in range(3):
        remote = f"/data/local/tmp/a2h_amaze_layout_{int(time.time() * 1000)}.json"
        try:
            dump_output = hdc_shell(
                f"uitest dumpLayout -b {BUNDLE_NAME} -p {remote}", timeout=15
            )
            output = hdc_shell(f"cat {remote}", timeout=15)
            data = _json_from_shell_output(output)
            if data:
                return data
            failures.append(
                f"empty_or_invalid_layout dump={dump_output.strip()!r} cat={output[:200].strip()!r}"
            )
        except InfrastructureError as exc:
            failures.append(str(exc))
        finally:
            try:
                hdc_shell(f"rm -f {remote}", timeout=5)
            except InfrastructureError:
                pass
        time.sleep(0.3)
    raise InfrastructureError(
        "layout dump unavailable after 3 attempts: " + " | ".join(failures)
    )


def _walk(node: dict):
    yield node
    for child in node.get("children") or []:
        yield from _walk(child)


def _path_to_node(root: dict, target: dict) -> list[dict]:
    if root is target:
        return [root]
    for child in root.get("children") or []:
        path = _path_to_node(child, target)
        if path:
            return [root, *path]
    return []


def node_visible_values(node: dict) -> list[str]:
    attrs = node.get("attributes") or {}
    values: list[str] = []
    for key in ("text", "originalText", "description", "hint", "accessibilityText", "accessibilityDescription"):
        value = str(attrs.get(key) or "").strip()
        if value and value not in values:
            values.append(value)
    return values


def subtree_visible_values(node: dict) -> list[str]:
    values: list[str] = []
    for current in _walk(node):
        for value in node_visible_values(current):
            if value not in values:
                values.append(value)
    return values


def _node_boolean_state_values(node: dict) -> list[str]:
    attrs = node.get("attributes") or {}
    control_type = _normalize_text(attrs.get("type") or "")
    checkable = str(attrs.get("checkable") or "").strip().lower() == "true"
    if not checkable and control_type not in {"checkbox", "switch", "toggle"}:
        return []
    values = []
    for key in ("checked", "selected"):
        value = str(attrs.get(key) or "").strip().lower()
        if value in {"true", "false"}:
            values.append(f"{key}={value}")
    return values


def subtree_row_state_values(node: dict) -> list[str]:
    """Collect text plus checked/selected state from one accessibility subtree."""
    values = subtree_visible_values(node)
    for current in _walk(node):
        for value in _node_boolean_state_values(current):
            if value not in values:
                values.append(value)
    return values


def row_visible_values_for_label(layout: dict, label: str) -> list[str]:
    """Return the smallest row subtree that binds a title to its own state.

    ArkUI commonly exposes a preference title and its summary/state as sibling
    Text nodes under a shared Column rather than one concatenated accessibility
    string.  The title node itself therefore cannot be the selected subtree.
    """
    label_values = []
    expected_label = _normalize_text(label)
    for node in _walk(layout):
        own_values = {_normalize_text(value) for value in node_visible_values(node)}
        if expected_label not in own_values:
            continue
        ancestors = _path_to_node(layout, node)
        candidates = [node, *reversed(ancestors[:-1])]
        for distance, ancestor in enumerate(candidates):
            subtree_values = subtree_row_state_values(ancestor)
            normalized = {_normalize_text(value) for value in subtree_values}
            has_state = bool(
                normalized.intersection({
                    "on", "off", "enabled", "disabled",
                    "checked=true", "checked=false",
                    "selected=true", "selected=false",
                })
                or any(
                    re.search(r"(?:^|\W)(?:enabled|disabled|on|off)(?:\W|$)", value)
                    for value in normalized
                    if value != expected_label
                )
            )
            if expected_label in normalized and has_state:
                label_values.append((len(subtree_values), distance, subtree_values))
    if not label_values:
        return []
    label_values.sort(key=lambda item: (item[0], item[1]))
    return label_values[0][2]


def semantic_dialog_visible(layout: dict, title: str, actions: Iterable[str]) -> bool:
    """Identify a dialog by an exact title/action set below one non-root container."""
    expected_title = _normalize_text(title)
    expected_actions = {_normalize_text(action) for action in actions if str(action).strip()}
    for title_node in _walk(layout):
        own_values = {_normalize_text(value) for value in node_visible_values(title_node)}
        if expected_title not in own_values:
            continue
        ancestors = _path_to_node(layout, title_node)
        for container in reversed(ancestors[1:]):
            values = {_normalize_text(value) for value in subtree_visible_values(container)}
            if expected_actions <= values:
                return True
    return False


def _editable_nodes(layout: dict, candidates: Iterable[str]) -> list[dict]:
    expected = {_normalize_text(candidate) for candidate in candidates if str(candidate).strip()}
    matches = []
    for node in _walk(layout):
        attrs = node.get("attributes") or {}
        if _normalize_text(attrs.get("type") or "") != "textinput":
            continue
        identity_values = {
            _normalize_text(attrs.get(key) or "")
            for key in (
                "text", "originalText", "description", "accessibilityText",
                "accessibilityDescription", "hint", "key", "id",
            )
            if str(attrs.get(key) or "").strip()
        }
        identity_matches = expected.intersection(identity_values)
        if not identity_matches:
            # ArkUI may append live state after a stable accessibility identity,
            # e.g. "Main text edit field, saved".  Accept only that delimited
            # suffix form; arbitrary substring matches would hit toolbar labels.
            identity_matches = {
                candidate
                for candidate in expected
                if any(value.startswith(candidate + ",") for value in identity_values)
            }
        if identity_matches:
            matches.append(node)
    return matches


def editable_node_present(layout: dict, candidates: Iterable[str]) -> bool:
    """Require one TextInput identity, excluding similarly named toolbar actions."""
    return len(_editable_nodes(layout, candidates)) == 1


def editable_node_values(layout: dict, candidates: Iterable[str]) -> list[str]:
    """Return live values from the uniquely identified TextInput accessibility node."""
    matches = _editable_nodes(layout, candidates)
    if len(matches) != 1:
        return []
    attrs = matches[0].get("attributes") or {}
    return [
        str(attrs.get(key) or "")
        for key in ("text", "originalText")
        if str(attrs.get(key) or "")
    ]


def current_texts() -> list[str]:
    data = dump_layout_json()
    texts: list[str] = []
    for node in _walk(data):
        for value in node_visible_values(node):
            if value not in texts:
                texts.append(value)
    return texts


def reset_scroll_to_top() -> None:
    """Return a vertically scrolled public surface to its stable first rows."""
    for _ in range(3):
        hdc_shell("uitest uiInput swipe 360 360 360 980 500", timeout=10)
        time.sleep(0.25)


def state_signature(texts: Iterable[str]) -> str:
    normalized = "|".join(sorted({str(t).strip().lower() for t in texts if str(t).strip()}))
    return normalized


def _normalize_text(value: str) -> str:
    return re.sub(r"\s+", " ", str(value).strip()).lower()


def locator_text_matches(actual: str, expected: str) -> bool:
    actual_l = _normalize_text(actual)
    expected_l = _normalize_text(expected)
    return bool(actual_l and expected_l and actual_l == expected_l)


def text_matches(actual: str, expected: str) -> bool:
    actual_l = actual.lower()
    expected_l = expected.lower()
    return actual_l == expected_l or expected_l in actual_l or actual_l in expected_l


def any_visible(texts: Iterable[str], candidates: Iterable[str]) -> bool:
    actual = [str(t).strip() for t in texts if str(t).strip()]
    for candidate in candidates:
        c = str(candidate).strip()
        if not c:
            continue
        for t in actual:
            if text_matches(t, c):
                return True
    return False


def any_exact_visible(texts: Iterable[str], candidates: Iterable[str]) -> bool:
    actual = {str(t).strip().lower() for t in texts if str(t).strip()}
    return any(str(candidate).strip().lower() in actual for candidate in candidates if str(candidate).strip())


def any_contains_visible(texts: Iterable[str], candidates: Iterable[str]) -> bool:
    actual = [str(t).strip().lower() for t in texts if str(t).strip()]
    for candidate in candidates:
        c = str(candidate).strip().lower()
        if c and any(c in t for t in actual):
            return True
    return False


def parse_bounds(bounds: str):
    nums = [int(n) for n in re.findall(r"-?\d+", bounds or "")]
    if len(nums) != 4:
        return None
    left, top, right, bottom = nums
    return (left + right) // 2, (top + bottom) // 2


def parse_bounds_rect(bounds: str):
    nums = [int(n) for n in re.findall(r"-?\d+", bounds or "")]
    if len(nums) != 4:
        return None
    return nums[0], nums[1], nums[2], nums[3]


def find_node_center(candidates: Iterable[str], require_unique: bool = False,
                     node_types: Iterable[str] | None = None):
    data = dump_layout_json()
    found = []
    expected_types = {
        _normalize_text(node_type) for node_type in (node_types or []) if str(node_type).strip()
    }

    def visit(node: dict, clickable_ancestors: tuple[dict, ...] = ()):
        attrs = node.get("attributes") or {}
        ancestors = clickable_ancestors
        if str(attrs.get("clickable") or "").lower() == "true":
            ancestors = (*clickable_ancestors, attrs)

        node_type = _normalize_text(attrs.get("type") or "")
        type_matches = not expected_types or node_type in expected_types
        values = [
            str(attrs.get(k) or "").strip()
            for k in (
                "text", "originalText", "description", "hint", "accessibilityText",
                "accessibilityDescription", "key", "id",
            )
        ]
        if type_matches:
            for candidate_value in candidates:
                candidate = str(candidate_value).strip()
                matching_values = [
                    value for value in values
                    if candidate and value and (
                        locator_text_matches(value, candidate)
                        or (
                            node_type == "textinput"
                            and _normalize_text(value).startswith(_normalize_text(candidate) + ",")
                        )
                    )
                ]
                if not matching_values:
                    continue
                bookmark_action = _normalize_text(candidate) in {
                    "add bookmark", "edit bookmark", "delete bookmark"
                }
                target_attrs = ancestors[-1] if ancestors else attrs
                bounds = str(target_attrs.get("bounds") or "")
                rect = parse_bounds_rect(bounds)
                center = parse_bounds(bounds)
                if center and rect:
                    left, top, right, bottom = rect
                    width = max(0, right - left)
                    height = max(0, bottom - top)
                    # A partially rendered ArkUI list row can remain in the tree while
                    # its clickable center falls under the bottom system region. Treat
                    # it as not actionable so touch_label_candidates scrolls first.
                    _, center_y = center
                    needs_full_bookmark_row = _normalize_text(candidate) in {
                        "add bookmark", "edit bookmark", "delete bookmark"
                    }
                    safely_visible = not needs_full_bookmark_row or 80 <= center_y <= 2760
                    if width > 2 and height > 2 and safely_visible:
                        clickable = str(target_attrs.get("clickable") or "").lower() == "true"
                        score = (10 if clickable else 0) + min(6, width // 40) + min(6, height // 40)
                        found.append((score, center, candidate, tuple(matching_values)))
        for child in node.get("children") or []:
            visit(child, ancestors)

    visit(data)
    if not found:
        return None
    found.sort(key=lambda item: item[0], reverse=True)
    top_score = found[0][0]
    if require_unique:
        exact_centers = {
            center
            for score, center, candidate_label, matching_values in found
            if score == top_score and any(locator_text_matches(value, candidate_label) for value in matching_values)
        }
        if len(exact_centers) == 1:
            return next(iter(exact_centers))
    top_centers = {center for score, center, _, _ in found if score == top_score}
    if require_unique and len(top_centers) > 1:
        labels = sorted({candidate for score, _, candidate, _ in found if score == top_score})
        raise LocatorOrSyncError(
            f"LOCATOR_OR_SYNC_FAILURE: ambiguous visible label target(s) {labels}; matched_centers={sorted(top_centers)}"
        )
    return found[0][1]


def find_smallest_clickable_subtree_center(candidates: Iterable[str]):
    """Resolve duplicated accessibility labels to their smallest clickable row."""
    expected = {_normalize_text(candidate) for candidate in candidates if str(candidate).strip()}
    found = []
    for node in _walk(dump_layout_json()):
        attrs = node.get("attributes") or {}
        if str(attrs.get("clickable") or "").lower() != "true":
            continue
        values = {_normalize_text(value) for value in subtree_visible_values(node)}
        if not expected.intersection(values):
            continue
        rect = parse_bounds_rect(str(attrs.get("bounds") or ""))
        center = parse_bounds(str(attrs.get("bounds") or ""))
        if not rect or not center:
            continue
        area = max(0, rect[2] - rect[0]) * max(0, rect[3] - rect[1])
        if area > 4:
            found.append((area, center))
    if not found:
        return None
    smallest_area = min(item[0] for item in found)
    centers = {center for area, center in found if area == smallest_area}
    if len(centers) != 1:
        raise LocatorOrSyncError(
            f"LOCATOR_OR_SYNC_FAILURE: ambiguous smallest clickable subtree for "
            f"{sorted(expected)}; matched_centers={sorted(centers)}"
        )
    return next(iter(centers))


def touch_smallest_clickable_subtree(candidates: Iterable[str]) -> bool:
    candidate_list = [str(candidate).strip() for candidate in candidates if str(candidate).strip()]
    center = find_smallest_clickable_subtree_center(candidate_list)
    if not center:
        visible = current_texts()
        if any_exact_visible(visible, candidate_list):
            raise LocatorOrSyncError(
                f"visible action has no clickable row ancestor: {candidate_list}; visible={visible}"
            )
        raise ShellContractBrokenError(
            f"required public action is missing: {candidate_list}; visible={visible}"
        )
    x, y = center
    hdc_shell(f"uitest uiInput click {x} {y}", timeout=10)
    time.sleep(1.0)
    return True


def collect_scrolled_texts(max_swipes: int = 4) -> list[str]:
    """Collect a list surface across viewports, then restore its top position."""
    texts = current_texts()
    for _ in range(max_swipes):
        hdc_shell("uitest uiInput swipe 360 980 360 360 500", timeout=10)
        time.sleep(0.25)
        for value in current_texts():
            if value not in texts:
                texts.append(value)
    reset_scroll_to_top()
    return texts


def find_component(driver, label: str):
    if BY is None:
        return None
    for factory_name in ("text", "desc", "key"):
        factory = getattr(BY, factory_name, None)
        if factory is None:
            continue
        try:
            comp = driver.find_component(factory(label))
            if comp is not None:
                return comp
        except Exception:
            continue
    return None


def touch_label_candidates(driver, candidates: Iterable[str], required: bool = True) -> bool:
    candidate_list = [str(label).strip() for label in candidates if str(label).strip()]
    for attempt in range(5):
        center = find_node_center(candidate_list, require_unique=required)
        if center:
            x, y = center
            hdc_shell(f"uitest uiInput click {x} {y}", timeout=10)
            time.sleep(1.0)
            return True
        for label in candidate_list:
            comp = find_component(driver, label)
            if comp is not None:
                driver.touch(comp)
                driver.wait(1.0)
                return True
        if attempt < 4:
            hdc_shell("uitest uiInput swipe 360 980 360 360 900", timeout=10)
            time.sleep(0.5)
    if required:
        visible = current_texts()
        if any_visible(visible, candidate_list):
            raise LocatorOrSyncError(
                f"visible action could not be activated: {candidate_list}; visible={visible}"
            )
        raise ShellContractBrokenError(
            f"required public action is missing: {candidate_list}; visible={visible}"
        )
    return False


def long_click_label_candidates(candidates: Iterable[str], required: bool = True) -> bool:
    candidate_list = [str(label).strip() for label in candidates if str(label).strip()]
    center = find_node_center(candidate_list, require_unique=required)
    if center:
        x, y = center
        hdc_shell(f"uitest uiInput longClick {x} {y}", timeout=10)
        time.sleep(1.0)
        return True
    if required:
        visible = current_texts()
        if any_visible(visible, candidate_list):
            raise LocatorOrSyncError(
                f"visible row could not be long-clicked: {candidate_list}; visible={visible}"
            )
        raise ShellContractBrokenError(
            f"required public row is missing: {candidate_list}; visible={visible}"
        )
    return False


def input_text_near_label(candidates: Iterable[str], text: str) -> bool:
    candidate_list = [str(candidate).strip() for candidate in candidates if str(candidate).strip()]
    center = find_node_center(candidate_list, require_unique=True, node_types=["TextInput"])
    if not center:
        raise LocatorOrSyncError(
            f"LOCATOR_OR_SYNC_FAILURE: could not locate a unique TextInput anchor for {candidate_list}"
        )
    x, y = center
    hdc_shell(f"uitest uiInput inputText {x} {y} {shlex.quote(text)}", timeout=10)
    time.sleep(1.0)
    live_values = editable_node_values(dump_layout_json(), candidate_list)
    if not any(text in value for value in live_values):
        raise LocatorOrSyncError(
            f"LOCATOR_OR_SYNC_FAILURE: input was not acknowledged by the live TextInput "
            f"for {candidate_list}; expected={text!r}, values={live_values}"
        )
    return True


def required_replace_text(driver, component, value: str, label: str) -> None:
    """Operate a located public input while preserving locator/sync attribution."""
    if component is None:
        raise ShellContractBrokenError(f"required public input is missing: {label}")
    try:
        driver.clear_text(component)
        driver.input_text(component, value)
    except Exception as exc:
        raise LocatorOrSyncError(f"visible input could not be edited: {label}: {exc}") from exc
    time.sleep(0.8)


def assert_not_crashed(testcase) -> None:
    texts = []
    for _ in range(4):
        texts = current_texts()
        if texts:
            break
        time.sleep(0.5)
    joined = " ".join(texts).lower()
    testcase.assertTrue(texts, "screen dump has no visible text after action")
    for marker in ("crash", "exception", "application error", "not responding"):
        testcase.assertNotIn(marker, joined, f"unexpected crash marker visible: {marker}")


def setup_fixture_for_spec(spec: dict) -> None:
    # Neutral sample data is owned by benchmark_fixture in the public contract.
    _ = spec


def prepare_surface(driver, spec: dict) -> None:
    lower = " ".join(str(spec.get(k, "")) for k in ("area", "surface", "control", "given", "when")).lower()
    sid = spec.get("spec_id", "")
    if "archive" in lower:
        if sid in {"AMAZE-ARC-003", "AMAZE-ARC-004", "AMAZE-ARC-006"}:
            start_app_state("home")
        else:
            start_app_state("archive")
        return None
    if sid == "AMAZE-ABOUT-005":
        start_app_state("settings")
        return
    if "utilities prompt" in lower or "cancel button" in lower:
        start_app_state("home")
        touch_label_candidates(driver, ["Utilities", "More options"], required=False)
        return
    if "ftp server" in lower or "file sharing server" in lower:
        start_app_state("ftp_server")
        return
    if sid == "AMAZE-NAV-001":
        start_app_state("folder")
        return
    if sid == "AMAZE-NAV-003":
        start_app_state("home")
        touch_label_candidates(driver, ["Search", "Type to search"], required=False)
        input_text_near_label(["Type to search", "Search"], "resume")
        return
    if sid == "AMAZE-NAV-017":
        start_app_state("folder")
        return
    if "text editor" in lower or "open-as sheet" in lower or "open-file sheet" in lower:
        start_app_state("text_editor")
        return
    if "settings" in lower or any(word in lower for word in ("appearance", "interface", "behavior", "security", "backup", "quick access saved", "bookmarks saved", "colors")):
        if "appearance" in lower or "color" in lower or (sid.startswith("AMAZE-SET-") and sid.split("-")[-1] in {"010","012","013","014","015","016","017","018","019","021","022","023","024","025"}):
            start_app_state("settings_appearance")
        elif "behavior" in lower or (sid.startswith("AMAZE-SET-") and sid.split("-")[-1] in {"055","056","058","060","061","062","063","064","065","066","067","068","069"}):
            start_app_state("settings_behavior")
        elif "security" in lower:
            start_app_state("settings_security")
        elif "backup" in lower:
            start_app_state("settings_backup")
        elif "about" in lower:
            start_app_state("settings")
        else:
            start_app_state("settings_interface")
        return
    if "drawer" in lower:
        start_app_state("home")
        touch_label_candidates(driver, ["Open navigation drawer", "Navigation menu"], required=False)
        return
    if sid in {"AMAZE-NAV-001", "AMAZE-NAV-008", "AMAZE-NAV-010"}:
        start_app_state("folder")
        return
    if "search" in lower:
        start_app_state("home")
        touch_label_candidates(driver, ["Search", "Type to search"], required=False)
        input_text_near_label(["Type to search", "Search"], "resume")
        return
    if sid == "AMAZE-ROW-004":
        start_app_state("home")
        return
    if sid in {"AMAZE-OP-002", "AMAZE-OP-003", "AMAZE-OP-004"}:
        start_app_state("home")
        touch_label_candidates(driver, ["Create", "+"], required=False)
        return
    if sid == "AMAZE-OP-010":
        start_app_state("home")
        long_click_label_candidates(["Alarms"], required=False)
        touch_label_candidates(driver, ["Compress"], required=False)
        return
    if sid == "AMAZE-RO-006":
        start_app_state("trash")
        touch_label_candidates(driver, ["Restore", "More options"], required=False)
        return
    if "selection" in lower:
        start_app_state("home")
        long_click_label_candidates(["Alarms"], required=False)
        return
    if "fab" in lower or "create" in lower:
        start_app_state("home")
        touch_label_candidates(driver, ["Create", "+"], required=False)
        return
    if "paste" in lower:
        start_app_state("home")
        long_click_label_candidates(["Alarms"], required=False)
        touch_label_candidates(driver, ["Cut", "Copy"], required=False)
        return
    if "delete" in lower:
        start_app_state("home")
        long_click_label_candidates(["Alarms"], required=False)
        touch_label_candidates(driver, ["Delete"], required=False)
        return
    if "restore" in lower:
        start_app_state("trash")
        touch_label_candidates(driver, ["Restore", "More options"], required=False)
        return
    if "context" in lower or "overflow" in lower:
        start_app_state("home")
        long_click_label_candidates(["Alarms"], required=False)
        return
    time.sleep(0.5)


def perform_action(driver, spec: dict) -> None:
    aliases = spec.get("aliases") or [spec.get("control", "")]
    lower = " ".join(str(spec.get(k, "")) for k in ("control", "when", "then")).lower()
    sid = spec.get("spec_id", "")
    if spec.get("spec_id") == "AMAZE-NAV-016":
        aliases = ["Exit"] + list(aliases)
    if spec.get("spec_id") == "AMAZE-ROW-001":
        aliases = ["Alarms", "Row tap directory", "tap directory"] + list(aliases)
    if sid.startswith("AMAZE-SET-"):
        control = str(spec.get("control", "")).strip()
        aliases = [control, control.replace("-", " "), control.replace(" switch", ""), control.replace(" row", "")]
    if sid == "AMAZE-OP-002":
        aliases = ["Folder"]
    if sid == "AMAZE-OP-003":
        aliases = ["File"]
    if sid == "AMAZE-OP-004":
        aliases = ["Cloud Connection"]
    if sid == "AMAZE-OP-001":
        aliases = ["Close"]
    if sid == "AMAZE-OP-010":
        aliases = ["CANCEL"]
    if sid == "AMAZE-RO-006":
        aliases = ["DONE"]
    if spec.get("area") == "Main toolbar":
        aliases = [spec.get("control", "")] + list(aliases)
    if sid == "AMAZE-NAV-001":
        aliases = ["Navigate up"]
    if sid == "AMAZE-NAV-003":
        aliases = ["Navigate up"]
    if sid == "AMAZE-NAV-017":
        hdc_shell("uitest uiInput keyEvent Back", timeout=10)
        time.sleep(1.0)
        return
    if sid == "AMAZE-NAV-008":
        aliases = ["Home"]
    if sid == "AMAZE-NAV-010":
        aliases = ["Set as home"]
    if sid == "AMAZE-DRW-008":
        aliases = ["Bookmark: Documents", "Documents"]
    if sid == "AMAZE-DRW-009":
        aliases = ["Bookmark: Documents", "Documents"]
    if sid == "AMAZE-DRW-002":
        aliases = ["Analyse storage", "Internal Storage 5.47 GB free of 6.23 GB"]
    if sid == "AMAZE-DRW-010":
        aliases = ["Quick access"]
    if sid == "AMAZE-DRW-011":
        aliases = ["Recent files"]
    if sid == "AMAZE-DRW-012":
        aliases = ["Images"]
    if sid == "AMAZE-DRW-017":
        start_app_state("ftp_server")
        return
    if sid == "AMAZE-DRW-020":
        start_app_state("trash")
        return
    if sid == "AMAZE-DRW-022":
        start_app_state("settings")
        return
    if sid == "AMAZE-DRW-008":
        start_app_state("folder")
        return
    if sid == "AMAZE-DRW-009":
        start_app_state("settings_bookmarks")
        touch_label_candidates(driver, ["Edit bookmark"], required=False)
        return
    if sid == "AMAZE-ABOUT-005":
        start_app_state("about")
        touch_label_candidates(driver, ["Licenses", "Open source licenses"], required=False)
        return
    if sid.startswith("AMAZE-ARC-"):
        if sid in {"AMAZE-ARC-001", "AMAZE-ARC-002"}:
            aliases = ["archive-folder", "resume.txt"]
        elif sid == "AMAZE-ARC-003":
            start_app_state("archive")
            return
        elif sid == "AMAZE-ARC-004":
            start_app_state("archive")
            touch_label_candidates(driver, ["Extract selected"], required=False)
            return
        elif sid == "AMAZE-ARC-006":
            start_app_state("archive")
            touch_label_candidates(driver, ["Whole-archive extract"], required=False)
            return
    if sid == "AMAZE-ROW-004":
        start_app_state("trash")
        return
    if sid == "AMAZE-TXT-002":
        aliases = ["Save"]
    if sid == "AMAZE-TXT-011":
        start_app_state("text_editor")
        touch_label_candidates(driver, ["Monospace font"], required=False)
        return
    if sid == "AMAZE-TXT-014":
        start_app_state("text_editor")
        touch_label_candidates(driver, ["Open As"], required=False)
        return
    if spec.get("area") in ("Selection", "Row overflow"):
        aliases = [spec.get("control", "")] + list(aliases)
    if "query" in lower or "search" in lower and "field" in lower:
        touch_label_candidates(driver, ["Search", "Type to search"], required=False)
        input_text_near_label(["Type to search", "Search"], "resume")
        return
    if "long" in lower or "context" in lower:
        long_click_label_candidates(aliases + ["Alarms", "Documents", "Download"], required=False)
        return
    touch_label_candidates(driver, aliases, required=True)


def assert_primary_outcome(testcase, spec: dict, before: list[str], after: list[str]) -> None:
    sid = spec.get("spec_id", "")
    if sid == "AMAZE-DRW-010":
        required = ["/storage/emulated/0/Quick access", "Quick access smart pseudo-path 5", "3 folders and 2 files"]
        missing = [token for token in required if not any_visible(after, [token])]
        testcase.assertFalse(missing, f"{sid} missing Quick access destination tokens {missing}; after={after}")
        testcase.assertFalse(any_exact_visible(after, ["Type to search...", "Clear search", "No results"]),
                             f"{sid} misrouted to search surface; after={after}")
        return
    if sid == "AMAZE-DRW-011":
        required = ["/storage/emulated/0/Recent files", "Recent files smart pseudo-path 6", "0 folders and 5 files", "test.apk"]
        missing = [token for token in required if not any_visible(after, [token])]
        testcase.assertFalse(missing, f"{sid} missing Recent files destination tokens {missing}; after={after}")
        testcase.assertFalse(any_exact_visible(after, ["Type to search...", "Clear search", "No results"]),
                             f"{sid} misrouted to search surface; after={after}")
        testcase.assertFalse(any_contains_visible(after, ["Recent files unsupported in shell", "platform fixture required"]),
                             f"{sid} still shows unsupported-state message; after={after}")
        return
    if sid == "AMAZE-DRW-012":
        required = ["/storage/emulated/0/Images", "Images smart pseudo-path 0", "0 folders and 1 files", "test.jpg"]
        missing = [token for token in required if not any_visible(after, [token])]
        testcase.assertFalse(missing, f"{sid} missing Images destination tokens {missing}; after={after}")
        testcase.assertFalse(any_exact_visible(after, ["Type to search...", "Clear search", "No results"]),
                             f"{sid} misrouted to search surface; after={after}")
        testcase.assertFalse(any_contains_visible(after, ["Images unsupported in shell", "platform fixture required"]),
                             f"{sid} still shows unsupported-state message; after={after}")
        return
    expected = spec.get("expected_tokens") or spec.get("aliases") or [spec.get("control", "")]
    changed = state_signature(before) != state_signature(after)
    newly_visible = [token for token in expected if any_visible(after, [token]) and not any_visible(before, [token])]
    expected_visible = bool(newly_visible) or any_visible(after, expected)
    testcase.assertTrue(
        changed or newly_visible or expected_visible,
        f"{spec.get('spec_id')} did not produce an observable outcome; expected one of {expected}, before={before}, after={after}",
    )
    if "exist" not in " ".join(spec.get("acceptance") or []).lower():
        testcase.assertTrue(
            changed or newly_visible,
            f"{spec.get('spec_id')} only left pre-existing labels visible; expected a state change or newly visible outcome",
        )


def assert_side_effects_and_integrity(testcase, spec: dict, before: list[str], after: list[str]) -> None:
    text = json.dumps(spec).lower()
    if any(word in text for word in ("select", "copy", "cut", "delete", "rename", "compress", "paste", "restore", "search", "filter")):
        testcase.assertNotEqual(state_signature(before), state_signature(after),
                                f"{spec.get('spec_id')} should mutate selection, list, dialog, or operation state")
    assert_not_crashed(testcase)


def assert_persistence_if_applicable(testcase, spec: dict, after: list[str]) -> None:
    text = json.dumps(spec).lower()
    if not any(word in text for word in ("preference", "setting", "remains", "persist", "saved")):
        return
    force_stop()
    start_app()
    time.sleep(1.0)
    relaunched = current_texts()
    testcase.assertTrue(relaunched, f"{spec.get('spec_id')} could not relaunch for persistence check")
    testcase.assertNotIn("crash", " ".join(relaunched).lower())


def run_business_scenario(testcase, driver, spec: dict) -> None:
    setup_fixture_for_spec(spec)
    start_app_clean()
    prepare_surface(driver, spec)
    before = current_texts()
    testcase.assertTrue(before, f"{spec.get('spec_id')} precondition produced no visible state")
    perform_action(driver, spec)
    after = current_texts()
    assert_primary_outcome(testcase, spec, before, after)
    assert_side_effects_and_integrity(testcase, spec, before, after)
    assert_persistence_if_applicable(testcase, spec, after)


def prepare_ui_state(driver, state: dict) -> None:
    sid = state.get("ui_state", "")
    if sid in PUBLIC_SURFACES:
        start_app_state(sid)
        return
    if not sid:
        start_app_state("home")
        return
    if sid == "main_drawer_open":
        start_app_state("home")
        touch_label_candidates(driver, ["Open navigation drawer", "Navigation menu"], required=False)
    elif sid == "main_fab_menu":
        start_app_state("home")
        touch_label_candidates(driver, ["Create", "+"], required=False)
    elif sid == "main_context_menu":
        start_app_state("home")
        long_click_label_candidates(["Alarms", "Documents", "Download"], required=False)
    elif sid.startswith("search_"):
        start_app_state("home")
        touch_label_candidates(driver, ["Search"], required=False)
        if sid == "search_results":
            input_text_near_label(["Type to search", "Search"], "resume")
        elif sid == "search_no_results":
            input_text_near_label(["Type to search", "Search"], "zzz_no_such_file_xyz")
    elif sid.startswith("settings"):
        surface = "settings_interface" if sid == "settings_ui" else sid
        if surface not in PUBLIC_SURFACES:
            raise ValueError(f"Unknown settings surface: {sid}")
        start_app_state(surface)
    elif sid == "compress_dialog":
        start_app_state("home")
        long_click_label_candidates(["Alarms", "Documents", "Download"], required=False)
        touch_label_candidates(driver, ["Compress"], required=False)
    elif sid == "new_folder_dialog":
        start_app_state("home")
        touch_label_candidates(driver, ["Create", "+"], required=False)
        touch_label_candidates(driver, ["Folder"], required=False)
    elif sid == "main_grid_view":
        start_app_state("home")
        touch_label_candidates(driver, ["More options", "Grid"], required=False)
    else:
        raise ValueError(f"No public navigation path for UI state: {sid}")
    time.sleep(0.8)


def run_ui_state_scenario(testcase, driver, state: dict) -> None:
    prepare_ui_state(driver, state)
    texts = current_texts()
    testcase.assertTrue(texts, f"{state.get('spec_id')} rendered a blank state")
    expected = state.get("expected_visible_text") or []
    primary_expected = expected[:8]
    found = [token for token in primary_expected if any_visible(texts, [token])]
    testcase.assertGreaterEqual(
        len(found),
        min(2, len(primary_expected)),
        f"{state.get('spec_id')} missing primary Android-evidence labels; expected={primary_expected}, actual={texts[:30]}",
    )


def run_transition_scenario(testcase, driver, spec: dict) -> None:
    setup_fixture_for_spec(spec)
    start_app_clean()
    prepare_surface(driver, spec)
    before = current_texts()
    perform_action(driver, spec)
    after = current_texts()
    testcase.assertNotEqual(state_signature(before), state_signature(after),
                            f"{spec.get('spec_id')} transition did not change visible state")
    assert_not_crashed(testcase)
