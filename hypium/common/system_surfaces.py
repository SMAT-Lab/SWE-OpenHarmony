# -*- coding: utf-8 -*-
"""Fail-closed probes and semantic controls for foreground system surfaces."""
import os
import re
import time

from hypium import BY

from .failure_classification import (
    ImplementationFailure,
    LocatorOrSyncError,
    OracleNotReconstructableError,
)
from .hypium_errors import LOCATOR_EXCEPTIONS
from .implementation_independent import (
    component_text,
    components_by_type,
    public_text_components,
    touch_component,
)

PLATFORM_MEDIA_KEYS = {
    'previous': 'control_center_media_card_previous',
    'play_pause': 'control_center_media_card_play_or_pause',
    'next': 'control_center_media_card_next',
}

_ACTION_ALIASES = {
    'previous': ('previous', 'previous track', 'skip previous', '⏮'),
    'play_pause': ('play', 'pause', 'play or pause', 'play/pause', '▶', '⏸'),
    'next': ('next', 'next track', 'skip next', '⏭'),
}


def foreground_bundle_from_dump(raw: str) -> str:
    """Extract the foreground page bundle from ability-manager output."""
    lines = raw.splitlines()
    candidates = []
    for index, line in enumerate(lines):
        match = re.search(r'(?:bundle|process) name \[([^\]]+)\]', line, re.IGNORECASE)
        if not match:
            continue
        block_lines = []
        for following in lines[index + 1:index + 12]:
            if re.search(r'(?:bundle|process) name \[[^\]]+\]', following, re.IGNORECASE):
                break
            block_lines.append(following)
        foreground = any(re.fullmatch(
            r'\s*(?:app )?state #foreground(?:ing)?(?:\s+start time \[\d+\])?\s*',
            following,
            re.IGNORECASE,
        ) for following in block_lines)
        page = any(re.fullmatch(
            r'\s*ability type \[page\]\s*', following, re.IGNORECASE,
        ) for following in block_lines)
        # API 22 can leave a newly launched browser PAGE in INITIAL/BEGIN while
        # its window is already the public surface and the source app is background.
        # Prefer that page-shaped launch record over foreground service/process
        # noise (notably SceneBoard), but never over an explicit foreground PAGE.
        transitional_page = page and any(re.fullmatch(
            r'\s*state #initial(?:\s+start time \[\d+\])?\s*',
            following,
            re.IGNORECASE,
        ) for following in block_lines) and any(re.fullmatch(
            r'\s*app state #begin\s*', following, re.IGNORECASE,
        ) for following in block_lines)
        if foreground:
            rank = 0 if page else 2
        elif transitional_page:
            rank = 1
        else:
            continue
        candidates.append((rank, index, match.group(1)))
    if candidates:
        return min(candidates)[2]
    focus_lines = [
        line for line in lines
        if any(token in line.lower() for token in (
            'focus', 'foreground', 'top ability', 'mission top',
        ))
    ]
    for line in focus_lines:
        bundles = re.findall(r'[a-zA-Z][\w]*(?:\.[\w]+){2,}', line)
        if bundles:
            return bundles[-1]
    return ''


def foreground_bundle(hdc_shell) -> str:
    """Return the currently foregrounded bundle using a strict shell callback."""
    return foreground_bundle_from_dump(hdc_shell('aa dump -a'))


def foreground_ui_extension_owner_from_dump(raw: str, app_bundle: str) -> str:
    """Resolve one foreground UI extension rooted in the host application.

    HarmonyOS keeps a host UIAbility foreground while a picker runs in a
    provider-owned ``UIEXTENSION`` process.  Ground the external owner through
    the public ability-manager relationship instead of treating the host as the
    visible surface owner.
    """
    records = re.split(r'(?=^\s*uri \[[^\]]+\])', raw, flags=re.MULTILINE)
    owners = set()
    for record in records:
        if not re.search(r'ability type \[UIEXTENSION\]', record, re.IGNORECASE):
            continue
        if not re.search(r'(?:app )?state #FOREGROUND', record, re.IGNORECASE):
            continue
        owner_match = re.search(
            r'bundle name \[([^\]]+)\]', record, re.IGNORECASE,
        )
        host_match = re.search(
            r'root host bundle name \[([^\]]+)\]', record, re.IGNORECASE,
        )
        if not owner_match or not host_match:
            continue
        owner = owner_match.group(1)
        if host_match.group(1) == app_bundle and owner != app_bundle:
            owners.add(owner)
    if len(owners) == 1:
        return next(iter(owners))
    return ''


def focused_system_surface_from_dump(raw: str) -> str:
    """Extract a focused system-overlay window from WindowManagerService output."""
    tokens = (
        r'SCBDropdownPanel\d*',
        r'SysUI_Dropdown',
        r'ControlCenter(?:Window|Panel|Component)?\d*',
    )
    focus = re.compile(
        r'(?:focus(?:ed)?|top\s*(?:window|session)|active\s*(?:window|session))',
        re.IGNORECASE,
    )
    lines = raw.splitlines()
    for line in lines:
        if not focus.search(line):
            continue
        for token in tokens:
            match = re.search(token, line, re.IGNORECASE)
            if match:
                return match.group(0)

    # Current API 22 hidumper prints the focused window as a numeric ID on
    # one line and the window inventory above it. Resolve that public ID only
    # when it maps to exactly one recognized system-overlay row.
    focus_ids = {
        int(match.group(1))
        for line in lines
        for match in [re.search(r'^\s*Focus window:\s*(\d+)\s*$', line, re.IGNORECASE)]
        if match
    }
    if len(focus_ids) != 1:
        return ''
    focus_id = next(iter(focus_ids))
    owners = set()
    for line in lines:
        columns = line.split()
        if len(columns) < 4 or not columns[3].isdigit() or int(columns[3]) != focus_id:
            continue
        for token in tokens:
            match = re.search(token, columns[0], re.IGNORECASE)
            if match:
                owners.add(match.group(0))
    if len(owners) == 1:
        return next(iter(owners))
    return ''


def external_surface_owner(hdc_shell, app_bundle: str) -> str:
    """Resolve a non-app ability, hosted UI extension, or system overlay."""
    ability_dump = hdc_shell('aa dump -a')
    ability_owner = foreground_bundle_from_dump(ability_dump)
    if ability_owner and ability_owner != app_bundle:
        return ability_owner
    extension_owner = foreground_ui_extension_owner_from_dump(
        ability_dump, app_bundle,
    )
    if extension_owner:
        return extension_owner
    window_dump = hdc_shell("hidumper -s WindowManagerService -a '-a'")
    return focused_system_surface_from_dump(window_dump)


def require_external_system_owner(hdc_shell, app_bundle: str, action: str,
                                  timeout: float = 5.0, *, owner_predicate) -> str:
    """Require only the expected non-app owner for a public system action."""
    deadline = time.monotonic() + timeout
    observed = ''
    while time.monotonic() < deadline:
        observed = external_surface_owner(hdc_shell, app_bundle)
        if observed and owner_predicate(observed):
            return observed
        time.sleep(0.35)
    raise OracleNotReconstructableError(
        f'{action} did not expose the expected external system owner; '
        f'foreground_bundle={observed!r}'
    )


def require_external_system_surface(driver, hdc_shell, app_bundle: str,
                                    action: str, timeout: float = 5.0,
                                    *, owner_predicate,
                                    surface_predicate,
                                    missing_surface_failure=None) -> str:
    """Require a live non-app owner and its action-specific public UI.

    Owner ambiguity is an unreconstructable oracle. After the owner is grounded,
    callers may classify a missing business surface as ``ImplementationFailure``
    while browser/picker setup callers retain the historical oracle classification.
    """
    deadline = time.monotonic() + timeout
    observed = ''
    owner_seen = False
    while time.monotonic() < deadline:
        observed = external_surface_owner(hdc_shell, app_bundle)
        if not observed or not owner_predicate(observed):
            time.sleep(0.35)
            continue
        owner_seen = True
        try:
            components = public_text_components(driver)
        except LocatorOrSyncError:
            # A browser/picker can atomically replace its initial document while
            # public semantics are being enumerated. Treat that single stale-tree
            # snapshot as synchronization and retry within the existing bound.
            time.sleep(0.35)
            continue
        if components and surface_predicate(observed, components):
            return observed
        time.sleep(0.35)
    if owner_seen and missing_surface_failure is not None:
        raise missing_surface_failure(
            f'{action} opened the expected external owner but did not expose '
            'the required public business surface'
        )
    raise OracleNotReconstructableError(
        f'{action} did not expose the required external system surface; '
        f'foreground_bundle={observed!r}'
    )


def _bounds_tuple(component):
    try:
        bounds = component.getBounds()
        return bounds.left, bounds.top, bounds.right, bounds.bottom
    except LOCATOR_EXCEPTIONS as exc:
        raise LocatorOrSyncError(f'cannot inspect system-surface bounds: {exc}') from exc


def _component_type(component) -> str:
    method = getattr(component, 'getType', None)
    if not callable(method):
        return ''
    try:
        value = method()
    except LOCATOR_EXCEPTIONS as exc:
        raise LocatorOrSyncError(
            f'cannot inspect system-surface component type: {exc}'
        ) from exc
    return str(value or '')


def _unique_exact_text(driver, text: str, role: str):
    try:
        matches = list(driver.find_all_components(BY.text(text)) or [])
    except LOCATOR_EXCEPTIONS as exc:
        raise LocatorOrSyncError(
            f'could not locate media-card {role} {text!r}: {exc}'
        ) from exc
    distinct = {}
    for component in matches:
        try:
            marker = (_bounds_tuple(component), _component_type(component))
        except LocatorOrSyncError:
            # Control Center can rerender its Marquee between the exact-text query
            # and public property inspection. Skip only that stale result; the
            # remaining fresh set must still resolve uniquely and fail closed.
            continue
        distinct[marker] = component
    if len(distinct) == 1:
        return next(iter(distinct.values()))

    # Control Center's public Marquee semantics can expose its exact metadata
    # both on the Marquee and on a clipped Text leaf. Prefer one unique Marquee;
    # multiple Marquees remain ambiguous. This also handles an artist leaf whose
    # clipped bounds still lie wholly inside the window.
    marquees = {
        marker: component for marker, component in distinct.items()
        if marker[1].casefold() == 'marquee'
    }
    if len(marquees) == 1:
        return next(iter(marquees.values()))
    if len(marquees) > 1:
        raise OracleNotReconstructableError(
            f'media-card {role} {text!r} exposes multiple public Marquees: '
            f'{len(marquees)} matches'
        )

    # Other system surfaces can expose one exact leaf plus a fully off-window
    # duplicate. Resolve only the unique candidate whose center is in the public
    # window; retain fail-closed ambiguity for genuinely visible duplicates.
    visible = {}
    try:
        size = driver.get_window_size()
        width = int(size['width'] if isinstance(size, dict) else size[0])
        height = int(size['height'] if isinstance(size, dict) else size[1])
    except (*LOCATOR_EXCEPTIONS, KeyError, TypeError, ValueError) as exc:
        raise LocatorOrSyncError(
            f'could not inspect media-card window bounds: {exc}'
        ) from exc
    for marker, component in distinct.items():
        bounds = marker[0]
        center_x = (bounds[0] + bounds[2]) // 2
        center_y = (bounds[1] + bounds[3]) // 2
        if 0 <= center_x < width and 0 <= center_y < height:
            visible[marker] = component
    if len(visible) == 1:
        return next(iter(visible.values()))
    raise OracleNotReconstructableError(
        f'media-card {role} {text!r} is not unique: '
        f'{len(visible)} visible of {len(distinct)} matches'
    )


def _media_region(title_component, artist_component):
    title = _bounds_tuple(title_component)
    artist = _bounds_tuple(artist_component)
    title_cy = (title[1] + title[3]) // 2
    artist_cy = (artist[1] + artist[3]) // 2
    if abs(title_cy - artist_cy) > 240:
        raise OracleNotReconstructableError(
            'media-card title and artist are too far apart to identify one card'
        )
    left = min(title[0], artist[0]) - 180
    right = max(title[2], artist[2]) + 360
    top = min(title[1], artist[1]) - 180
    bottom = max(title[3], artist[3]) + 360
    return left, top, right, bottom


def _inside_region(component, region) -> bool:
    left, top, right, bottom = _bounds_tuple(component)
    center_x = (left + right) // 2
    center_y = (top + bottom) // 2
    r_left, r_top, r_right, r_bottom = region
    return r_left <= center_x <= r_right and r_top <= center_y <= r_bottom


def _normalize_action(action: str) -> str:
    normalized = action.strip().lower().replace('-', '_').replace(' ', '_')
    reverse_keys = {value: key for key, value in PLATFORM_MEDIA_KEYS.items()}
    normalized = reverse_keys.get(action, normalized)
    if normalized not in PLATFORM_MEDIA_KEYS:
        raise ValueError(
            f'unsupported media transport action {action!r}; '
            f'expected one of {tuple(PLATFORM_MEDIA_KEYS)}'
        )
    return normalized


def _platform_key_candidate(driver, action: str, region):
    if os.environ.get('A2H_DISABLE_SYSTEM_KEY_LOOKUP') == '1':
        return None
    key = PLATFORM_MEDIA_KEYS[action]
    # Keep these platform-owned identifiers literal so static policy can prove
    # the narrow allowlist; app-owned or computed BY.key selectors stay banned.
    if action == 'previous':
        selector = BY.key('control_center_media_card_previous')
    elif action == 'play_pause':
        selector = BY.key('control_center_media_card_play_or_pause')
    else:
        selector = BY.key('control_center_media_card_next')
    try:
        matches = list(driver.find_all_components(selector) or [])
    except LOCATOR_EXCEPTIONS as exc:
        raise LocatorOrSyncError(
            f'platform media-key lookup failed for {action}: {exc}'
        ) from exc
    matches = [component for component in matches if _inside_region(component, region)]
    if len(matches) > 1:
        raise OracleNotReconstructableError(
            f'platform media key {key!r} is ambiguous inside the verified card: '
            f'{len(matches)} matches'
        )
    return next(iter(matches), None)


def _semantic_candidates(driver, action: str, region, title: str, artist: str):
    aliases = {alias.casefold() for alias in _ACTION_ALIASES[action]}
    semantic = []
    structural = []
    seen = set()
    for component_type in ('Button', 'Image', 'SymbolGlyph', 'Text'):
        for component in components_by_type(driver, component_type):
            marker = _bounds_tuple(component)
            if marker in seen or not _inside_region(component, region):
                continue
            seen.add(marker)
            text = component_text(component).strip()
            if text in (title, artist):
                continue
            try:
                clickable = bool(component.isClickable())
            except (AttributeError, *LOCATOR_EXCEPTIONS) as exc:
                raise LocatorOrSyncError(
                    f'cannot inspect system media control clickability: {exc}'
                ) from exc
            if not clickable:
                continue
            structural.append(component)
            folded = text.casefold()
            if folded in aliases or any(
                    alias.isascii() and alias in folded for alias in aliases if alias):
                semantic.append(component)
    return semantic, structural


def require_media_artwork(driver, title: str, artist: str):
    """Require one visible image in the exact metadata-bound system media card.

    This proves a public system-UI outcome rather than an app log or app-owned
    selector. Multiple in-card images are ambiguous and therefore fail closed.
    """
    title_component = _unique_exact_text(driver, title, 'title')
    artist_component = _unique_exact_text(driver, artist, 'artist')
    region = _media_region(title_component, artist_component)
    images = {}
    title_bounds = _bounds_tuple(title_component)
    artist_bounds = _bounds_tuple(artist_component)
    title_height = max(1, title_bounds[3] - title_bounds[1])
    metadata_left = min(title_bounds[0], artist_bounds[0])
    for component in components_by_type(driver, 'Image'):
        if not _inside_region(component, region):
            continue
        bounds = _bounds_tuple(component)
        width = bounds[2] - bounds[0]
        height = bounds[3] - bounds[1]
        try:
            clickable = bool(component.isClickable())
        except (AttributeError, *LOCATOR_EXCEPTIONS) as exc:
            raise LocatorOrSyncError(
                f'cannot inspect system media artwork clickability: {exc}'
            ) from exc
        if (clickable or min(width, height) < title_height * 2
                or max(width, height) > min(width, height) * 1.5
                or bounds[0] > metadata_left + title_height):
            continue
        images[bounds] = component
    if not images:
        raise ImplementationFailure(
            f'system media card for {title!r} / {artist!r} exposes no visible artwork'
        )
    if len(images) != 1:
        raise OracleNotReconstructableError(
            f'system media artwork is ambiguous inside the verified card: '
            f'{len(images)} images'
        )
    return next(iter(images.values()))


def _structural_transport(structural, action: str, available_actions=None):
    """Resolve one exact public transport row by bounds and canonical order.

    Queue-edge availability is represented by control state, not necessarily
    removal from the system layout. API 22 keeps a disabled Next button visible
    on the final item, so public geometry must first identify the canonical
    three-slot transport and then apply ``available_actions`` as the business
    state contract.
    """
    actions = tuple(available_actions or ('previous', 'play_pause', 'next'))
    if action not in actions or not actions:
        raise ImplementationFailure(
            f'media action {action!r} is unavailable at this queue edge'
        )
    if any(item not in PLATFORM_MEDIA_KEYS for item in actions):
        raise ValueError(f'unsupported available media actions: {actions!r}')
    canonical = tuple(
        item for item in ('previous', 'play_pause', 'next') if item in actions
    )
    if canonical != actions:
        raise ValueError(f'available media actions are not in canonical order: {actions!r}')
    rows = []
    for component in sorted(
            structural,
            key=lambda item: ((_bounds_tuple(item)[1] + _bounds_tuple(item)[3]) // 2,
                              _bounds_tuple(item)[0])):
        bounds = _bounds_tuple(component)
        center_y = (bounds[1] + bounds[3]) // 2
        for row_y, row in rows:
            if abs(center_y - row_y) <= 36:
                row.append(component)
                break
        else:
            rows.append([center_y, [component]])
    exact_rows = []
    for _, row in rows:
        distinct = {_bounds_tuple(component): component for component in row}
        ordered = sorted(distinct.values(), key=lambda item: _bounds_tuple(item)[0])
        if len(ordered) == len(PLATFORM_MEDIA_KEYS):
            exact_rows.append(ordered)
    if not exact_rows:
        raise ImplementationFailure(
            'media transport exposes no complete three-slot structural row for '
            f'{actions!r}'
        )
    if len(exact_rows) != 1:
        raise OracleNotReconstructableError(
            'media transport exposes multiple three-slot structural rows for '
            f'{actions!r}: candidate_rows={len(exact_rows)}'
        )
    return exact_rows[0][('previous', 'play_pause', 'next').index(action)]


def require_media_transport(driver, title: str, artist: str, action: str,
                            *, available_actions=None):
    """Resolve a system media-card transport by metadata and semantic action.

    The platform-owned key is an optional fast path. Set
    ``A2H_DISABLE_SYSTEM_KEY_LOOKUP=1`` to force implementation-independent
    structural discovery. Both paths first bind the card to exact visible title
    and artist metadata, and every ambiguous fallback fails closed.
    """
    normalized = _normalize_action(action)
    actions = tuple(
        _normalize_action(item) for item in available_actions
    ) if available_actions is not None else None
    if actions is not None and normalized not in actions:
        raise ImplementationFailure(
            f'media action {normalized!r} is unavailable at this queue edge'
        )
    title_component = _unique_exact_text(driver, title, 'title')
    artist_component = _unique_exact_text(driver, artist, 'artist')
    region = _media_region(title_component, artist_component)

    private_candidate = _platform_key_candidate(driver, normalized, region)
    if private_candidate is not None:
        return private_candidate

    semantic, structural = _semantic_candidates(
        driver, normalized, region, title, artist,
    )
    distinct = {_bounds_tuple(component): component for component in semantic}
    if len(distinct) == 1:
        return next(iter(distinct.values()))
    if len(distinct) > 1:
        raise OracleNotReconstructableError(
            f'media action {normalized!r} is ambiguous inside the verified card: '
            f'{len(distinct)} semantic matches'
        )
    return _structural_transport(structural, normalized, actions)


def require_media_transport_absent(driver, title: str, artist: str, action: str,
                                   *, available_actions):
    """Prove an action is absent from one exact metadata-bound transport row.

    Semantic labels and platform-owned keys fail immediately when they expose the
    forbidden action. The structural fallback first checks for the canonical row
    with that action and then requires one exact row containing only the expected
    queue-edge actions. Ambiguous rows fail closed rather than being treated as
    absence.
    """
    normalized = _normalize_action(action)
    actions = tuple(_normalize_action(item) for item in available_actions)
    if normalized in actions:
        raise ValueError(
            f'absent media action {normalized!r} is listed as available: {actions!r}'
        )
    canonical = tuple(
        item for item in ('previous', 'play_pause', 'next') if item in actions
    )
    if canonical != actions or not actions:
        raise ValueError(
            f'available media actions are not in canonical order: {actions!r}'
        )

    title_component = _unique_exact_text(driver, title, 'title')
    artist_component = _unique_exact_text(driver, artist, 'artist')
    region = _media_region(title_component, artist_component)
    private_candidate = _platform_key_candidate(driver, normalized, region)
    if private_candidate is not None:
        raise ImplementationFailure(
            f'unexpected media action {normalized!r} is visible for '
            f'{title!r} / {artist!r}'
        )

    semantic, structural = _semantic_candidates(
        driver, normalized, region, title, artist,
    )
    distinct = {_bounds_tuple(component): component for component in semantic}
    if distinct:
        raise ImplementationFailure(
            f'unexpected media action {normalized!r} is visible for '
            f'{title!r} / {artist!r}: semantic_matches={len(distinct)}'
        )

    # A disabled queue-edge action can retain its public slot in API 22. Once
    # semantic labels and platform-owned action keys are absent, require one
    # exact canonical three-slot row and treat the unlabelled slot as disabled.
    _structural_transport(structural, actions[0], actions)


def touch_media_transport(driver, title: str, artist: str, action: str,
                          wait: float = 1.0, *, available_actions=None) -> None:
    """Tap a semantically grounded system media transport control."""
    normalized = _normalize_action(action)
    component = require_media_transport(
        driver, title, artist, normalized, available_actions=available_actions,
    )
    touch_component(driver, component, f'{title} / {artist} media {normalized}')
    wait_method = getattr(driver, 'wait', None)
    if callable(wait_method):
        try:
            wait_method(wait)
        except LOCATOR_EXCEPTIONS as exc:
            raise LocatorOrSyncError(
                f'could not wait for system media {normalized} result: {exc}'
            ) from exc
