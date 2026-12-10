"""Hypium-backed Markor driver using only public UI and generic app lifecycle APIs."""
from __future__ import annotations

import json
import os
import re
import subprocess
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Optional

import labels as L
from helpers import InfrastructureError, LocatorOrSyncError, MarkorDriver, ShellContractError

try:  # pragma: no cover - only available in the evaluator environment
    from hypium import BY  # type: ignore
    from hypium.uidriver.arkuidriver import ArkUiDriver  # type: ignore
    from hypium.uidriver.device_connector import connect_device  # type: ignore
    _HYPIUM_OK = True
except Exception as exc:  # pragma: no cover
    BY = None  # type: ignore
    ArkUiDriver = None  # type: ignore
    connect_device = None  # type: ignore
    _HYPIUM_OK = False
    _HYPIUM_IMPORT_ERROR = repr(exc)
else:
    _HYPIUM_IMPORT_ERROR = ""


def _hdc_bin() -> str:
    for key in ("HDC", "HDC_PATH", "HDC_BIN"):
        value = os.environ.get(key)
        if value:
            return value
    home = os.environ.get("DEVECO_STUDIO_HOME")
    if home:
        root = Path(home)
        for candidate in (
            root / "sdk" / "default" / "openharmony" / "toolchains" / "hdc.exe",
            root / "sdk" / "default" / "openharmony" / "toolchains" / "hdc",
        ):
            if candidate.exists():
                return str(candidate)
    return "hdc"


HDC = _hdc_bin()
BUNDLE = os.environ.get("MARKOR_BUNDLE", "net.gsantner.markor")
ABILITY = os.environ.get("MARKOR_ABILITY", "EntryAbility")
TARGET = os.environ.get("TARGET_DEVICE", "")
_SHARED_ARK_DRIVER: Optional[Any] = None


def _hdc_args() -> list[str]:
    args = [HDC]
    if TARGET:
        args.extend(["-t", TARGET])
    return args


def _run_hdc(*args: str, timeout: float = 30.0) -> subprocess.CompletedProcess[str]:
    try:
        return subprocess.run(
            _hdc_args() + list(args),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            check=False,
        )
    except Exception as exc:
        raise InfrastructureError(f"HDC command failed: {exc}") from exc


def _hdc_shell(command: str, timeout: float = 30.0) -> str:
    result = _run_hdc("shell", command, timeout=timeout)
    return (result.stdout or "") + (result.stderr or "")


def _force_stop() -> None:
    # A freshly started uitest RPC proxy can briefly serialize HDC shell calls.
    # Keep the same bundle-scoped stop and allow that transient queue to drain.
    _hdc_shell(f"aa force-stop {BUNDLE}", timeout=30.0)


def _start_app(surface: str = "") -> None:
    command = f"aa start -a {ABILITY} -b {BUNDLE}"
    if surface:
        command += f" --ps benchmark_surface {surface} --ps benchmark_fixture default_files"
    output = _hdc_shell(command, timeout=12.0)
    lowered = output.lower()
    if "error" in lowered and "start ability successfully" not in lowered:
        raise InfrastructureError(f"app launch failed: {output.strip()}")


def _app_is_running() -> bool:
    output = _hdc_shell(f"pidof {BUNDLE}", timeout=8.0)
    return bool(re.fullmatch(r"\s*\d+(?:\s+\d+)*\s*", output))


def _app_dump() -> str:
    return _hdc_shell("aa dump -a 2>/dev/null", timeout=8.0)


@dataclass(frozen=True)
class LaunchSnapshot:
    route: str
    visible_texts: tuple[str, ...]
    running: bool
    foreground: bool
    ui_bundle: str = ""

    @property
    def owns_ui(self) -> bool:
        return self.ui_bundle == BUNDLE

    @property
    def has_ui(self) -> bool:
        return self.owns_ui and bool(self.route or self.visible_texts)


def _app_is_foreground() -> bool:
    output = _app_dump()
    if BUNDLE not in output:
        return False
    lines = output.splitlines()
    foreground_markers = ("state #FOREGROUND", "app state #FOREGROUND")
    for idx, line in enumerate(lines):
        if f"bundle name [{BUNDLE}]" in line or f"process name [{BUNDLE}]" in line:
            block = "\n".join(lines[idx: idx + 8])
            if any(marker in block for marker in foreground_markers):
                return True
    lowered = output.lower()
    focus_markers = ("focus", "foreground", "top ability", "mission top")
    for line in lowered.splitlines():
        if BUNDLE.lower() in line and any(marker in line for marker in focus_markers):
            return True
    return False


def _layout_tree() -> object:
    output = _hdc_shell("uitest dumpLayout", timeout=20.0)
    matches = re.findall(r"(/data/local/tmp/layout_\d+\.json)", output)
    if not matches:
        return {}
    raw = _hdc_shell(f"cat {matches[-1]}", timeout=20.0)
    try:
        return json.loads(raw)
    except Exception:
        return {}


def _node_attributes() -> list[dict[str, object]]:
    result: list[dict[str, object]] = []

    def walk(node: object) -> None:
        if isinstance(node, dict):
            attrs = node.get("attributes")
            if isinstance(attrs, dict):
                result.append(attrs)
            for value in node.values():
                walk(value)
        elif isinstance(node, list):
            for value in node:
                walk(value)

    walk(_layout_tree())
    return result


def _node_text(attrs: dict[str, object]) -> str:
    value = attrs.get("text") or attrs.get("originalText")
    return value.strip() if isinstance(value, str) else ""


def _node_id(attrs: dict[str, object]) -> str:
    return str(attrs.get("id") or "")


def _id_matches(attrs: dict[str, object], arkid: str) -> bool:
    node_id = _node_id(attrs)
    return node_id == arkid or node_id.endswith("/" + arkid)


def _selector_present_in_layout(*, key: str = "", text: str = "", id: str = "") -> bool:
    """Distinguish a visible-but-unlocatable control from a missing implementation."""
    for attrs in _node_attributes():
        if key and str(attrs.get("key") or "") == key:
            return True
        if id and _id_matches(attrs, id):
            return True
        if text:
            values = {
                _node_text(attrs),
                str(attrs.get("description") or "").strip(),
                str(attrs.get("accessibilityText") or "").strip(),
                str(attrs.get("accessibilityDescription") or "").strip(),
            }
            if text in values:
                return True
    return False


def _attribute_bounds(attrs: dict[str, object]) -> Optional[tuple[int, int, int, int]]:
    bounds = str(attrs.get("bounds") or attrs.get("origBounds") or "")
    match = re.fullmatch(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]", bounds)
    if match is None:
        return None
    return tuple(int(value) for value in match.groups())  # type: ignore[return-value]


def _selector_bounds(*, key: str = "", id: str = "") -> Optional[tuple[int, int, int, int]]:
    """Return exact public-selector bounds from the current dumpLayout."""
    for attrs in _node_attributes():
        if (key and str(attrs.get("key") or "") == key) or (id and _id_matches(attrs, id)):
            return _attribute_bounds(attrs)
    return None


def _selector_center(*, key: str = "", id: str = "") -> Optional[tuple[int, int]]:
    """Return the center of an exact public selector from dumpLayout bounds."""
    bounds = _selector_bounds(key=key, id=id)
    if bounds is None:
        return None
    left, top, right, bottom = bounds
    return ((left + right) // 2, (top + bottom) // 2)


def _text_centers_within(text: str, bounds: tuple[int, int, int, int]) -> list[tuple[int, int]]:
    """Find exact visible text centers geometrically contained by public bounds."""
    parent_left, parent_top, parent_right, parent_bottom = bounds
    centers: list[tuple[int, int]] = []
    for attrs in _node_attributes():
        if _node_text(attrs) != text or _bool_attribute(attrs.get("visible")) is False:
            continue
        text_bounds = _attribute_bounds(attrs)
        if text_bounds is None:
            continue
        left, top, right, bottom = text_bounds
        center = ((left + right) // 2, (top + bottom) // 2)
        if parent_left <= center[0] <= parent_right and parent_top <= center[1] <= parent_bottom:
            centers.append(center)
    return centers


def _bool_attribute(value: object) -> Optional[bool]:
    if isinstance(value, bool):
        return value
    if isinstance(value, str) and value.strip().lower() in ("true", "false"):
        return value.strip().lower() == "true"
    return None


def _layout_enabled(*, key: str = "", text: str = "", id: str = "") -> Optional[bool]:
    def walk(node: object, inherited: bool = True) -> Optional[bool]:
        if isinstance(node, dict):
            attrs = node.get("attributes")
            effective = inherited
            if isinstance(attrs, dict):
                own = _bool_attribute(attrs.get("enabled"))
                if own is not None:
                    effective = inherited and own
                if (
                    (bool(key) and str(attrs.get("key") or "") == key)
                    or (bool(text) and _node_text(attrs) == text)
                    or (bool(id) and str(attrs.get("id") or "") == id)
                ):
                    return effective
            for child_key, value in node.items():
                if child_key == "attributes":
                    continue
                found = walk(value, effective)
                if found is not None:
                    return found
        elif isinstance(node, list):
            for value in node:
                found = walk(value, inherited)
                if found is not None:
                    return found
        return None

    return walk(_layout_tree())


def _layout_bundle(attrs: Optional[list[dict[str, object]]] = None) -> str:
    for item in attrs if attrs is not None else _node_attributes():
        bundle = str(item.get("bundleName") or "")
        if bundle:
            return bundle
    return ""


def _route_from_layout_texts(
    visible_texts: tuple[str, ...] = (),
    attrs_snapshot: Optional[list[dict[str, object]]] = None,
) -> str:
    attrs = attrs_snapshot if attrs_snapshot is not None else _node_attributes()
    if _layout_bundle(attrs) != BUNDLE:
        return ""
    keys = {str(item.get("key") or "") for item in attrs}
    ids = {str(item.get("id") or "") for item in attrs}
    # Main's To-Do and QuickNote tabs intentionally reuse the public editor
    # field. The bottom-navigation shell is the stronger route discriminator.
    if set(L.BOTTOM_NAV_KEYS.values()).issubset(keys):
        return L.ROUTE_MAIN
    if L.EDITOR_FIELD_ID in ids or L.EDITOR_SAVE_KEY in keys:
        return L.ROUTE_EDITOR
    if L.SHI_EDITOR_ID in ids:
        return L.ROUTE_SHARE_INTO
    settings_keys = {
        L.SETTINGS_ROOT_TITLE_KEY,
        L.SETTINGS_GENERAL_KEY,
        L.SETTINGS_NOTEBOOK_KEY,
        L.SETTINGS_HIGHLIGHT_KEY,
        L.SETTINGS_PREVIEW_FIRST_KEY,
        L.SETTINGS_BACKUP_KEY,
    }
    if settings_keys.intersection(keys):
        return L.ROUTE_SETTINGS
    if L.INTRO_NEXT_KEY in keys or L.INTRO_DONE_KEY in keys:
        return L.ROUTE_INTRO
    if L.PERMISSION_OK_KEY in keys:
        return L.ROUTE_PERMISSION
    if any(key in keys for key in L.BOTTOM_NAV_KEYS.values()):
        return L.ROUTE_MAIN
    if visible_texts:
        if any(text in visible_texts for text in ("General", "Editor Settings", "Markdown")):
            return L.ROUTE_SETTINGS
        if any(text in visible_texts for text in ("Format link", "QuickNote", "notes.md")):
            return L.ROUTE_SHARE_INTO
        if any(text in visible_texts for text in ("Storage permission required to read and write files", "Exit")):
            return L.ROUTE_PERMISSION
        if any(text in visible_texts for text in ("Markor", "Next", "Skip")):
            return L.ROUTE_INTRO
        if any(text in visible_texts for text in ("Notebook", "To-Do", "QuickNote", "More")):
            return L.ROUTE_MAIN
    return ""


def dump_visible_texts() -> list[str]:
    return [text for text in (_node_text(attrs) for attrs in _node_attributes()) if text]


def _launch_snapshot() -> LaunchSnapshot:
    attrs = _node_attributes()
    ui_bundle = _layout_bundle(attrs)
    visible_texts = tuple(
        text for text in (_node_text(item) for item in attrs) if text
    )
    route = (
        _route_from_layout_texts(visible_texts, attrs)
        if ui_bundle == BUNDLE else ""
    )
    return LaunchSnapshot(
        route=route,
        visible_texts=visible_texts,
        running=_app_is_running(),
        foreground=_app_is_foreground(),
        ui_bundle=ui_bundle,
    )


def _classify_launch_failure(snapshot: LaunchSnapshot, expected_route: str) -> AssertionError:
    route = snapshot.route
    if snapshot.running and not snapshot.has_ui:
        return LocatorOrSyncError(
            "LOCATOR_OR_SYNC_FAILURE: app process stayed alive but no public UI became visible"
        )
    if not snapshot.running:
        visible_owner = snapshot.ui_bundle or "<no foreground UI>"
        return AssertionError(
            "IMPLEMENTATION_FAILURE: Markor process terminated before the required "
            f"public UI appeared; currently visible bundle is {visible_owner}"
        )
    if not snapshot.foreground:
        return ShellContractError(
            "SHELL_CONTRACT_BROKEN: default ability did not keep the Markor bundle in the foreground"
        )
    if route and route != expected_route:
        return ShellContractError(
            "SHELL_CONTRACT_BROKEN: default ability opened "
            f"{route} instead of {expected_route}"
        )
    return LocatorOrSyncError(
        "LOCATOR_OR_SYNC_FAILURE: app stayed foreground but the required public UI did not stabilize"
    )


def _row_title_matches(title: str) -> list[dict[str, object]]:
    return [
        attrs for attrs in _node_attributes()
        if _id_matches(attrs, L.NOTEBOOK_ROW_TITLE_ID) and _node_text(attrs) == title
    ]


def _texts_for_key_in_tree(tree: dict[str, object], key: str) -> tuple[bool, list[str]]:
    def collect(node: object, values: list[str]) -> None:
        if isinstance(node, dict):
            attrs = node.get("attributes")
            if isinstance(attrs, dict):
                text = _node_text(attrs)
                if text:
                    values.append(text)
            for value in node.values():
                collect(value, values)
        elif isinstance(node, list):
            for value in node:
                collect(value, values)

    def find(node: object) -> tuple[bool, list[str]]:
        if isinstance(node, dict):
            attrs = node.get("attributes")
            if isinstance(attrs, dict) and str(attrs.get("key") or "") == key:
                values: list[str] = []
                collect(node, values)
                return True, values
            for value in node.values():
                present, found = find(value)
                if present:
                    return True, found
        elif isinstance(node, list):
            for value in node:
                present, found = find(value)
                if present:
                    return True, found
        return False, []

    return find(tree)


def _ensure_uitest_healthy() -> None:
    listed = _run_hdc("list", "targets", timeout=10.0)
    targets = [
        line.strip().split()[0]
        for line in listed.stdout.splitlines()
        if line.strip() and "Empty" not in line
    ]
    if TARGET and TARGET not in targets:
        raise InfrastructureError(f"target {TARGET} is not connected")


class HypiumMarkorDriver(MarkorDriver):
    def __init__(self, *, shared_ark: Any = None) -> None:
        self._ark: Optional[Any] = shared_ark
        if self._ark is None:
            self._connect()

    def _connect(self) -> None:
        if not _HYPIUM_OK:
            raise InfrastructureError(f"hypium import failed: {_HYPIUM_IMPORT_ERROR}")
        _ensure_uitest_healthy()
        kwargs: dict[str, object] = {}
        if TARGET:
            kwargs["device_sn"] = TARGET
        device = connect_device(connector="hdc", **kwargs)
        self._ark = ArkUiDriver.create(device)
        try:
            self._ark.config.component_find_backend = "uitree"
            self._ark.config.after_action_wait_time = 0
        except Exception:
            pass

    def _refresh(self) -> None:
        if self._ark is None:
            return
        try:
            self._ark._component_finder._uitree_finder._uitree.refresh()
        except Exception:
            pass

    def _after_action(self) -> None:
        time.sleep(0.12)
        self._refresh()

    def _build_by(self, *, key: str = "", text: str = "", id: str = "") -> Any:
        if key:
            return BY.key(key)
        if text:
            return BY.text(text)
        if id:
            return BY.id(id)
        raise ValueError("selector is empty")

    def _find(
        self,
        *,
        key: str = "",
        text: str = "",
        id: str = "",
        timeout_ms: int = 1800,
    ) -> Any:
        if self._ark is None:
            return None
        try:
            return self._ark.waitForComponent(
                self._build_by(key=key, text=text, id=id),
                timeout_ms,
            )
        except Exception:
            return None

    def _require(self, *, key: str = "", text: str = "", id: str = "") -> Any:
        component = self._find(key=key, text=text, id=id)
        if component is None:
            selector = key or text or id
            if _selector_present_in_layout(key=key, text=text, id=id):
                raise LocatorOrSyncError(
                    "LOCATOR_OR_SYNC_FAILURE: visible public control could not be "
                    f"resolved by Hypium: {selector}"
                )
            raise AssertionError(
                f"IMPLEMENTATION_FAILURE: required public control is missing: {selector}"
            )
        return component

    def launch_app(self, route: str = L.ROUTE_MAIN) -> None:
        surface = L.SURFACE_BY_ROUTE.get(route, "")
        expected_route = route or L.ROUTE_MAIN
        _force_stop()
        # aa force-stop can return before the process teardown is observable.
        # Starting immediately in that window lets the delayed stop kill the
        # newly launched owner. Serialize the same bundle's lifecycle by waiting
        # for confirmed absence before issuing the single start command.
        stop_deadline = time.time() + 12.0
        while time.time() < stop_deadline:
            if not _app_is_running():
                # Require a quiescent absence window, not a single empty pidof.
                # SceneBoard can report process absence before completing the
                # queued force-stop; starting inside that gap lets the old stop
                # terminate the replacement process.
                time.sleep(5.0)
                if not _app_is_running():
                    break
            time.sleep(0.2)
        else:
            # The uitest daemon can relaunch the just-stopped ability while the
            # stop is draining. This is lifecycle cleanup, not a scored action:
            # stop that daemon-owned replacement once, then require another
            # stable absence window before the single test launch.
            _force_stop()
            second_deadline = time.time() + 12.0
            while time.time() < second_deadline:
                if not _app_is_running():
                    time.sleep(5.0)
                    if not _app_is_running():
                        break
                time.sleep(0.2)
            else:
                raise InfrastructureError(
                    "Markor process remained alive after serialized bundle cleanup"
                )
        _start_app(surface)
        deadline = time.time() + 8.0
        last_snapshot: Optional[LaunchSnapshot] = None
        while time.time() < deadline:
            self._after_action()
            snapshot = _launch_snapshot()
            last_snapshot = snapshot
            if snapshot.foreground and snapshot.route == expected_route:
                return
            if snapshot.running and not snapshot.foreground and snapshot.has_ui:
                break
            time.sleep(0.2)
        raise _classify_launch_failure(last_snapshot or _launch_snapshot(), expected_route)

    def force_stop_and_relaunch(self, route: str = L.ROUTE_MAIN) -> None:
        self.launch_app(route)

    def reset_app_data(self) -> None:
        _force_stop()
        output = _hdc_shell(f"bm clean -n {BUNDLE} -d", timeout=20.0)
        if "error" in output.lower() and "success" not in output.lower():
            _force_stop()
            time.sleep(0.5)
            output = _hdc_shell(f"bm clean -n {BUNDLE} -d", timeout=20.0)
            if "error" in output.lower() and "success" not in output.lower():
                raise InfrastructureError(f"app data reset failed: {output.strip()}")
        # bm clean returns before the ability/process teardown and preference
        # deletion are always observable by the next aa start. Explicitly stop
        # the same target bundle again after cleaning, then wait for process
        # absence so the next test cannot reopen the preceding editor route.
        _force_stop()
        deadline = time.time() + 5.0
        while time.time() < deadline:
            if not _app_is_running():
                time.sleep(0.5)
                return
            time.sleep(0.2)
        # The platform uitest daemon may immediately relaunch the default ability
        # after the successful bundle-data clean. Stop that fresh process once
        # more; launch_app() establishes the required clean foreground instance.
        _force_stop()
        time.sleep(0.5)

    def is_app_running(self) -> bool:
        return _app_is_running()

    def is_app_foreground(self) -> bool:
        return _app_is_foreground()

    def press_back(self) -> None:
        if self._ark is None:
            raise InfrastructureError("ArkUiDriver is unavailable")
        try:
            self._ark.pressBack()
        except Exception as exc:
            raise LocatorOrSyncError(f"LOCATOR_OR_SYNC_FAILURE: back failed: {exc}") from exc
        self._after_action()

    def current_route(self) -> str:
        attrs = _node_attributes()
        visible_texts = tuple(
            text for text in (_node_text(item) for item in attrs) if text
        )
        return _route_from_layout_texts(visible_texts, attrs)

    def current_title(self) -> str:
        for text in dump_visible_texts():
            if re.fullmatch(r"\d+\s*/\s*\d+", text):
                return text.replace(" ", "")
        for text in dump_visible_texts():
            if text in (
                "Notebook", "Favourites", "Recent", "Popular", "To-Do", "QuickNote",
                "Markdown files", "All notebook files",
            ):
                return text
        return ""

    def _click_component(self, component: Any, selector: str, long: bool = False) -> None:
        try:
            if long:
                component.longClick()
            else:
                component.click()
        except Exception as exc:
            raise LocatorOrSyncError(
                f"LOCATOR_OR_SYNC_FAILURE: action failed for {selector}: {exc}"
            ) from exc
        self._after_action()

    def click_by_key(self, key: str) -> None:
        fresh_owner_keys = {
            L.EDITOR_SAVE_KEY,
            L.EDITOR_SEARCH_KEY,
            L.ED_WORDWRAP_KEY,
            *L.FORMAT_KEYS.values(),
        }
        if key in fresh_owner_keys:
            # These controls rerender their editor toolbar/sheet immediately.
            # Resolve the enabled clickable semantic node from the current public
            # frame instead of dispatching through a proxy acquired before the
            # preceding text or sheet state transition.
            matches = [
                attrs for attrs in _node_attributes()
                if str(attrs.get("key") or "") == key
                and _bool_attribute(attrs.get("visible")) is not False
                and _bool_attribute(attrs.get("enabled")) is not False
                and _bool_attribute(attrs.get("clickable")) is not False
            ]
            if len(matches) == 1:
                bounds = _attribute_bounds(matches[0])
                if bounds is not None:
                    left, top, right, bottom = bounds
                    try:
                        self._ark.click((left + right) // 2, (top + bottom) // 2)
                    except Exception as exc:
                        raise LocatorOrSyncError(
                            f"LOCATOR_OR_SYNC_FAILURE: cannot tap fresh semantic owner {key}: {exc}"
                        ) from exc
                    self._after_action()
                    return
        if key in L.BOTTOM_NAV_KEYS.values():
            # Prefer the supported exact keyed component. Fall back to current
            # public bounds only when uitree omits that visible component.
            component = self._find(key=key)
            if component is not None:
                self._click_component(component, f"key={key}")
                return
            center = _selector_center(key=key)
            if center is not None:
                try:
                    self._ark.click(center[0], center[1])
                except Exception as exc:
                    raise LocatorOrSyncError(
                        f"LOCATOR_OR_SYNC_FAILURE: cannot tap fresh bottom-nav bounds {key}: {exc}"
                    ) from exc
                self._after_action()
                return
        if key in {
            L.SETTINGS_NOTEBOOK_KEY,
            L.SETTINGS_THEME_KEY,
            L.SETTINGS_COLOR_KEY,
        }:
            center = _selector_center(key=key)
            if center is not None:
                try:
                    self._ark.click(center[0], center[1])
                except Exception as exc:
                    raise LocatorOrSyncError(
                        f"LOCATOR_OR_SYNC_FAILURE: cannot tap settings row bounds {key}: {exc}"
                    ) from exc
                self._after_action()
                return
        component = self._find(key=key)
        if key == "action_overflow":
            # Resolve and tap the actual current owner from a fresh public tree.
            # Do not gate this on a second route dump: immediately after an
            # editor/back/editor transition that dump can briefly report Main
            # even though the current frame already exposes the overflow owner.
            # The exact keyed owner is sufficient and avoids retaining a stale
            # component proxy across those transitions.
            deadline = time.time() + 3.0
            center = _selector_center(key=key)
            while center is None and time.time() < deadline:
                if not _app_is_running():
                    raise InfrastructureError("Markor process terminated while waiting for editor overflow")
                time.sleep(0.12)
                self._refresh()
                center = _selector_center(key=key)
            if center is not None:
                try:
                    self._ark.click(center[0], center[1])
                except Exception as exc:
                    raise LocatorOrSyncError(
                        f"LOCATOR_OR_SYNC_FAILURE: cannot tap fresh editor overflow bounds: {exc}"
                    ) from exc
                self._after_action()
                return
        if component is not None:
            self._click_component(component, f"key={key}")
            return
        if component is None and key == "action_time" and self.current_route() == L.ROUTE_EDITOR:
            # Date entry can leave the software keyboard covering the bottom
            # toolbar after dialog confirmation. Back dismisses that transient
            # input surface; it does not change the editor route or assertion.
            self.press_back()
            component = self._find(key=key, timeout_ms=1800)
        if component is None and _selector_present_in_layout(key=key):
            # ArkUI occasionally exposes a public node in dumpLayout while
            # waitForComponent omits it. Resolve the exact selector's public
            # bounds rather than weakening or bypassing the interaction.
            center = _selector_center(key=key)
            if center is not None:
                try:
                    self._ark.click(center[0], center[1])
                except Exception as exc:
                    raise LocatorOrSyncError(
                        f"LOCATOR_OR_SYNC_FAILURE: cannot tap public selector bounds {key}: {exc}"
                    ) from exc
                self._after_action()
                return
            self._after_action()
            component = self._find(key=key, timeout_ms=2500)
        if component is None and key == "action_time" and self.current_route() == L.ROUTE_EDITOR:
            component = self._find(id="action_time", timeout_ms=700)
        if component is None and key == "action_time" and self.current_route() == L.ROUTE_EDITOR:
            component = self._find(text="Date and time", timeout_ms=700)
        if component is None and (key.startswith("action_") or key.startswith("abid_todotxt_")) and self.current_route() == L.ROUTE_EDITOR:
            if self._ark is None:
                raise InfrastructureError("ArkUiDriver is unavailable")
            # Editor actions are hosted in a horizontal bottom bar. Reveal
            # off-screen actions incrementally rather than treating them as a
            # missing shell control.
            # Search both directions because a preceding action can leave the
            # horizontal toolbar scrolled past an earlier control.
            for start_x, end_x in ((1120, 200), (200, 1120)):
                for _ in range(4):
                    try:
                        self._ark.swipe(start_x, 2600, end_x, 2600, 900)
                    except Exception as exc:
                        raise LocatorOrSyncError(
                            f"LOCATOR_OR_SYNC_FAILURE: cannot scroll editor actions: {exc}"
                        ) from exc
                    self._after_action()
                    component = self._find(key=key, timeout_ms=700)
                    if component is None and key == "action_time":
                        component = self._find(id="action_time", timeout_ms=400)
                    if component is None:
                        # ArkUI may only expose the action's accessibility text
                        # once it enters the viewport; preserve exact action
                        # semantics while using that stable public label.
                        action_text = {
                            "action_time": "Date and time",
                            "action_sort": "Sort by",
                            "abid_todotxt_archive_done_tasks": "Archive completed tasks",
                        }.get(key, "")
                        if action_text:
                            component = self._find(text=action_text, timeout_ms=400)
                    if component is not None:
                        break
                if component is not None:
                    break
        if component is None and key in {
            "action_time", "action_sort", "abid_todotxt_archive_done_tasks"
        } and self.current_route() == L.ROUTE_EDITOR:
            raise LocatorOrSyncError(
                f"LOCATOR_OR_SYNC_FAILURE: editor toolbar action could not be revealed: {key}"
            )
        self._click_component(component if component is not None else self._require(key=key), key)

    def click_by_text(self, text: str) -> None:
        self._click_component(self._require(text=text), text)

    def click_by_text_within_key(self, parent_key: str, text: str) -> None:
        if self._ark is None:
            raise InfrastructureError("ArkUiDriver is unavailable")
        deadline = time.time() + 5.0
        attrs_snapshot: list[dict[str, object]] = []
        parent_bounds = None
        while time.time() < deadline and parent_bounds is None:
            attrs_snapshot = _node_attributes()
            for attrs in attrs_snapshot:
                if str(attrs.get("key") or "") == parent_key:
                    parent_bounds = _attribute_bounds(attrs)
                    break
            if parent_bounds is None:
                self._after_action()
        if parent_bounds is None:
            if any(str(attrs.get("key") or "") == parent_key for attrs in attrs_snapshot):
                raise LocatorOrSyncError(
                    "LOCATOR_OR_SYNC_FAILURE: visible public parent has no usable bounds: "
                    f"{parent_key}"
                )
            raise AssertionError(
                f"IMPLEMENTATION_FAILURE: required public parent is missing: {parent_key}"
            )
        parent_left, parent_top, parent_right, parent_bottom = parent_bounds
        centers = []
        for attrs in attrs_snapshot:
            if _node_text(attrs) != text or _bool_attribute(attrs.get("visible")) is False:
                continue
            text_bounds = _attribute_bounds(attrs)
            if text_bounds is None:
                continue
            left, top, right, bottom = text_bounds
            center = ((left + right) // 2, (top + bottom) // 2)
            if parent_left <= center[0] <= parent_right and parent_top <= center[1] <= parent_bottom:
                centers.append(center)
        if len(centers) != 1:
            raise LocatorOrSyncError(
                "LOCATOR_OR_SYNC_FAILURE: exact visible text must identify one node within "
                f"{parent_key}: {text!r}; found {len(centers)}"
            )
        center = centers[0]
        try:
            self._ark.click(center[0], center[1])
        except Exception as exc:
            raise LocatorOrSyncError(
                "LOCATOR_OR_SYNC_FAILURE: cannot tap exact visible text within "
                f"{parent_key}: {text!r}: {exc}"
            ) from exc
        self._after_action()

    def _require_unique_row_title(self, title: str) -> Any:
        matches = _row_title_matches(title)
        if len(matches) != 1:
            raise LocatorOrSyncError(
                "LOCATOR_OR_SYNC_FAILURE: notebook row title must identify exactly "
                f"one visible entity: {title!r}; found {len(matches)}"
            )
        if self._ark is None:
            raise InfrastructureError("ArkUiDriver is unavailable")
        try:
            component = self._ark.waitForComponent(
                BY.id(L.NOTEBOOK_ROW_TITLE_ID).text(title),
                1800,
            )
        except Exception:
            component = None
        if component is None:
            raise LocatorOrSyncError(
                "LOCATOR_OR_SYNC_FAILURE: visible exact notebook row could not be "
                f"resolved by Hypium: {title!r}"
            )
        return component

    def click_row_by_title(self, title: str) -> None:
        matches = _row_title_matches(title)
        if len(matches) != 1:
            raise LocatorOrSyncError(
                "LOCATOR_OR_SYNC_FAILURE: notebook row title must identify exactly "
                f"one visible entity: {title!r}; found {len(matches)}"
            )
        # Resolve the actual clickable row owner from the same fresh layout used
        # to establish title uniqueness. The Text is a non-clickable child and a
        # center tap can land outside its Row's effective gesture region after a
        # rapid editor/back transition. The shell publishes a unique keyed Row for
        # each fixture, so use that live owner without relying on a stale proxy.
        owner_key = f"notebook_row__{title}"
        owner_matches: list[dict[str, object]] = []
        deadline = time.time() + 3.0
        while time.time() < deadline:
            owner_matches = [
                attrs for attrs in _node_attributes()
                if str(attrs.get("key") or "") == owner_key
                and _bool_attribute(attrs.get("visible")) is not False
            ]
            if len(owner_matches) == 1:
                break
            if not _app_is_running():
                raise InfrastructureError(
                    "Markor process terminated while resolving notebook row owner"
                )
            self._after_action()
        if len(owner_matches) != 1:
            raise LocatorOrSyncError(
                "LOCATOR_OR_SYNC_FAILURE: notebook row owner must identify exactly "
                f"one visible entity: {owner_key!r}; found {len(owner_matches)}"
            )
        bounds = _attribute_bounds(owner_matches[0])
        if bounds is None:
            raise LocatorOrSyncError(
                "LOCATOR_OR_SYNC_FAILURE: visible exact notebook row owner has no usable "
                f"bounds: {title!r}"
            )
        if self._ark is None:
            raise InfrastructureError("ArkUiDriver is unavailable")
        left, top, right, bottom = bounds
        try:
            self._ark.click((left + right) // 2, (top + bottom) // 2)
        except Exception as exc:
            raise LocatorOrSyncError(
                "LOCATOR_OR_SYNC_FAILURE: cannot tap fresh public notebook row "
                f"bounds for {title!r}: {exc}"
            ) from exc
        self._after_action()

    def click_by_id(self, arkid: str) -> None:
        self._click_component(self._require(id=arkid), arkid)

    def long_click_by_key(self, key: str) -> None:
        self._click_component(self._require(key=key), key, long=True)

    def long_click_by_text(self, text: str) -> None:
        self._click_component(self._require(text=text), text, long=True)

    def long_click_row_by_title(self, title: str) -> None:
        self._click_component(
            self._require_unique_row_title(title),
            f"notebook row {title!r}",
            long=True,
        )

    def _set_component_text(
        self,
        component: Any,
        text: str,
        selector: str,
        reacquire: Any,
    ) -> None:
        try:
            component.clearText()
            if text:
                component.inputText(text)
        except Exception:
            try:
                component.setText(text)
            except Exception as exc:
                raise LocatorOrSyncError(
                    f"LOCATOR_OR_SYNC_FAILURE: cannot set text for {selector}: {exc}"
                ) from exc
        self._after_action()
        current = reacquire()
        try:
            actual = current.getText() or ""
        except Exception as exc:
            raise LocatorOrSyncError(
                f"LOCATOR_OR_SYNC_FAILURE: cannot verify live text for {selector}: {exc}"
            ) from exc
        if actual != text:
            raise LocatorOrSyncError(
                "LOCATOR_OR_SYNC_FAILURE: live input value was not acknowledged for "
                f"{selector}: expected {text!r}, got {actual!r}"
            )

    def set_text_by_id(self, arkid: str, text: str) -> None:
        self._set_component_text(
            self._require(id=arkid),
            text,
            arkid,
            lambda: self._require(id=arkid),
        )

    def set_text_by_key(self, key: str, text: str) -> None:
        self._set_component_text(
            self._require(key=key),
            text,
            key,
            lambda: self._require(key=key),
        )

    def get_text_by_id(self, arkid: str) -> str:
        component = self._require(id=arkid)
        try:
            return component.getText() or ""
        except Exception as exc:
            raise LocatorOrSyncError(
                f"LOCATOR_OR_SYNC_FAILURE: cannot read text for {arkid}: {exc}"
            ) from exc

    def is_checked(self, key: str) -> bool:
        component = self._find(key=key)
        if component is not None:
            try:
                return bool(component.isChecked())
            except Exception as exc:
                raise LocatorOrSyncError(
                    f"LOCATOR_OR_SYNC_FAILURE: cannot read checked state for {key}: {exc}"
                ) from exc
        # A just-opened overflow sheet can be present in the fresh public tree
        # before Hypium resolves its Checkbox component. Read that exact keyed
        # node's public checked attribute instead of classifying it as missing.
        matches = [attrs for attrs in _node_attributes() if str(attrs.get("key") or "") == key]
        if len(matches) == 1:
            checked = _bool_attribute(matches[0].get("checked"))
            if checked is not None:
                return checked
            selected = _bool_attribute(matches[0].get("selected"))
            if selected is not None:
                return selected
            raise LocatorOrSyncError(
                f"LOCATOR_OR_SYNC_FAILURE: visible public control lacks checked state: {key}"
            )
        if not matches:
            raise AssertionError(f"IMPLEMENTATION_FAILURE: required public control is missing: {key}")
        raise LocatorOrSyncError(
            f"LOCATOR_OR_SYNC_FAILURE: public checked selector is ambiguous: {key}"
        )

    def is_selected(self, key: str) -> bool:
        component = self._find(key=key)
        if component is not None:
            try:
                if component.isSelected():
                    return True
            except Exception:
                pass
            try:
                description = component.getDescription() or ""
                if description.strip().lower() == "selected":
                    return True
            except Exception:
                pass
        for attrs in _node_attributes():
            if str(attrs.get("key") or "") != key:
                continue
            description = str(
                attrs.get("description")
                or attrs.get("accessibilityDescription")
                or ""
            )
            if description.strip().lower() == "selected":
                return True
        # Some public shells expose clickable bottom-nav keys but do not export
        # ArkUI's selected/description state. Infer only these four tabs from
        # their distinct, public destination controls; never from cached clicks.
        if key == L.BOTTOM_NAV_KEYS["notebook"]:
            return self.exists(key=L.FAB_NEW_KEY)
        if key == L.BOTTOM_NAV_KEYS["more"]:
            return self.exists(key=L.MORE_SETTINGS_KEY)
        if key == L.BOTTOM_NAV_KEYS["todo"]:
            return self.exists(key=L.TODO_SORT_PRIORITY_KEY)
        if key == L.BOTTOM_NAV_KEYS["quicknote"]:
            return self.exists(id=L.EDITOR_FIELD_ID)
        return False

    def is_enabled(self, *, key: str = "", text: str = "", id: str = "") -> bool:
        component = self._require(key=key, text=text, id=id)
        layout_value = _layout_enabled(key=key, text=text, id=id)
        try:
            value = component.isEnabled()
            if isinstance(value, str):
                component_value = value.strip().lower() == "true"
            else:
                component_value = bool(value)
            return component_value and layout_value is not False
        except Exception:
            if layout_value is not None:
                return layout_value
        raise LocatorOrSyncError(
            "LOCATOR_OR_SYNC_FAILURE: cannot read enabled state for "
            f"{key or text or id}"
        )

    def exists(self, *, key: str = "", text: str = "", id: str = "") -> bool:
        if self._find(key=key, text=text, id=id, timeout_ms=500) is not None:
            return True
        # waitForComponent can omit an exact public node that dumpLayout exposes
        # in the same settled frame. Existence is read-only, so accept the exact
        # selector from the public layout instead of misclassifying the shell as
        # absent; later interactions still resolve and click the same node.
        deadline = time.time() + 5.0
        while time.time() < deadline:
            if _selector_present_in_layout(key=key, text=text, id=id):
                return True
            self._after_action()
        return False

    def list_row_titles(self, list_id: str = L.NOTEBOOK_ROW_LIST_ID) -> list[str]:
        deadline = time.time() + 5.0
        attrs_snapshot: list[dict[str, object]] = []
        list_present = False
        while time.time() < deadline:
            attrs_snapshot = _node_attributes()
            list_present = any(_id_matches(attrs, list_id) for attrs in attrs_snapshot)
            if list_present:
                break
            self._after_action()
        if not list_present:
            raise LocatorOrSyncError(
                f"LOCATOR_OR_SYNC_FAILURE: public list not found: {list_id}"
            )
        titles: list[str] = []
        for attrs in attrs_snapshot:
            ark_id = str(attrs.get("id") or "")
            if ark_id != L.NOTEBOOK_ROW_TITLE_ID and not ark_id.endswith(
                "/" + L.NOTEBOOK_ROW_TITLE_ID
            ):
                continue
            text = _node_text(attrs)
            if text:
                titles.append(text)
        return titles

    def visible_texts(self) -> list[str]:
        return dump_visible_texts()

    def texts_for_key(self, key: str) -> list[str]:
        deadline = time.time() + 5.0
        while time.time() < deadline:
            present, texts = _texts_for_key_in_tree(_layout_tree(), key)
            if present:
                return texts
            self._after_action()
        raise LocatorOrSyncError(
            f"LOCATOR_OR_SYNC_FAILURE: public keyed row not found: {key}"
        )

    def set_cursor_line(self, line_index: int) -> None:
        if self._ark is None:
            raise InfrastructureError("ArkUiDriver is unavailable")
        component = self._require(id=L.EDITOR_FIELD_ID)
        try:
            text = component.getText() or ""
            component.click()
            # HarmonyOS key codes: DPAD_DOWN=2013, DPAD_LEFT=2014. Moving left
            # past the document length deterministically reaches offset zero;
            # moving down then selects the requested active line.
            for _ in range(len(text) + 1):
                self._ark.triggerKey(2014)
            for _ in range(max(0, line_index)):
                self._ark.triggerKey(2013)
            self._ark.pressBack()
        except Exception as exc:
            raise LocatorOrSyncError(
                f"LOCATOR_OR_SYNC_FAILURE: cannot place editor cursor: {exc}"
            ) from exc
        self._after_action()

    def selection_count(self) -> tuple[int, int]:
        for text in dump_visible_texts():
            match = re.fullmatch(r"(\d+)\s*/\s*(\d+)", text)
            if match:
                return int(match.group(1)), int(match.group(2))
        raise LocatorOrSyncError(
            "LOCATOR_OR_SYNC_FAILURE: visible selection count was not found"
        )


def make_driver() -> HypiumMarkorDriver:
    return HypiumMarkorDriver()


def make_shared_driver(force: bool = False) -> Any:
    global _SHARED_ARK_DRIVER
    if _SHARED_ARK_DRIVER is not None and not force:
        return _SHARED_ARK_DRIVER
    driver = HypiumMarkorDriver()
    _SHARED_ARK_DRIVER = driver._ark
    return _SHARED_ARK_DRIVER
