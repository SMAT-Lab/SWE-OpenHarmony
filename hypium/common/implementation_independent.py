# -*- coding: utf-8 -*-
"""Implementation-independent Hypium lookup primitives.

These helpers intentionally avoid app-owned ids and keys. They resolve controls
through public text/accessibility, component type, bounds, regions, and order.
"""
from hypium import BY

from .failure_classification import LocatorOrSyncError
from .hypium_errors import LOCATOR_EXCEPTIONS


def component_text(component) -> str:
    """Return public visible text, falling back to accessibility description."""
    for method_name in ('getText', 'getDescription'):
        method = getattr(component, method_name, None)
        if method is None:
            continue
        try:
            value = method()
        except LOCATOR_EXCEPTIONS as exc:
            raise LocatorOrSyncError(
                f'could not read {method_name} from enumerated component: {exc}'
            ) from exc
        if value:
            return str(value)
    return ''


def components_by_type(driver, component_type: str):
    """Enumerate all components of a public ArkUI type."""
    try:
        return list(driver.find_all_components(BY.type(component_type)) or [])
    except LOCATOR_EXCEPTIONS as exc:
        raise LocatorOrSyncError(
            f'component enumeration failed for type {component_type!r}: {exc}'
        ) from exc


def public_text_components(driver, component_types=(
        'Text', 'Button', 'staticText', 'heading', 'link',
        'rootWebArea', 'Web')):
    """Enumerate and de-duplicate public ArkUI and ArkWeb semantics."""
    components = []
    seen = set()
    for component_type in component_types:
        for component in components_by_type(driver, component_type):
            try:
                bounds = component.getBounds()
                public = component_text(component)
            except LOCATOR_EXCEPTIONS:
                # ArkWeb can rerender individual semantics between enumeration
                # and inspection. Ignore only that stale object; callers still
                # require the remaining live public surface to match.
                continue
            identity = (
                bounds.left, bounds.top, bounds.right, bounds.bottom,
                public,
            )
            if identity not in seen:
                seen.add(identity)
                components.append(component)
    return components


def require_component(driver, by, description: str):
    """Resolve a required non-private selector with typed lookup failure."""
    try:
        component = driver.find_component(by)
    except LOCATOR_EXCEPTIONS as exc:
        raise LocatorOrSyncError(
            f'required control lookup failed: {description}: {exc}'
        ) from exc
    if component is None:
        raise LocatorOrSyncError(f'required control not found: {description}')
    return component


def require_unique_text(driver, text: str, description: str = ''):
    """Resolve one control by visible text or exact accessibility description."""
    matches = []
    try:
        selectors = (BY.text(text), BY.description(text))
        for selector in selectors:
            for component in driver.find_all_components(selector) or []:
                try:
                    identity = component.getBounds()
                    marker = (
                        identity.left, identity.top, identity.right, identity.bottom,
                        component_text(component),
                    )
                except LOCATOR_EXCEPTIONS as exc:
                    raise LocatorOrSyncError(
                        f'could not inspect public label {description or text}: {exc}'
                    ) from exc
                if all(marker != found_marker for found_marker, _ in matches):
                    matches.append((marker, component))
    except LocatorOrSyncError:
        raise
    except LOCATOR_EXCEPTIONS as exc:
        raise LocatorOrSyncError(
            f'required public label lookup failed: {description or text}: {exc}'
        ) from exc
    if len(matches) != 1:
        raise LocatorOrSyncError(
            f'expected one public label {text!r} for {description or text}, '
            f'found {len(matches)}'
        )
    return next(iter(matches))[1]


def require_text_in_region(driver, text: str, *, left=None, right=None,
                           above=None, below=None, index=None,
                           description: str = ''):
    """Resolve duplicate visible labels by bounds, region, then visual order."""
    try:
        matches = list(driver.find_all_components(BY.text(text)) or [])
    except LOCATOR_EXCEPTIONS as exc:
        raise LocatorOrSyncError(
            f'region lookup failed for {description or text}: {exc}'
        ) from exc
    filtered = []
    for component in matches:
        try:
            bounds = component.getBounds()
        except LOCATOR_EXCEPTIONS as exc:
            raise LocatorOrSyncError(
                f'cannot read region bounds for {description or text}: {exc}'
            ) from exc
        center_x = (bounds.left + bounds.right) // 2
        center_y = (bounds.top + bounds.bottom) // 2
        if left is not None and center_x < left:
            continue
        if right is not None and center_x > right:
            continue
        if above is not None and center_y >= above:
            continue
        if below is not None and center_y <= below:
            continue
        filtered.append(component)
    filtered.sort(key=lambda item: (item.getBounds().top, item.getBounds().left))
    if index is not None:
        if index < 0 or index >= len(filtered):
            raise LocatorOrSyncError(
                f'public label {text!r} for {description or text} has '
                f'{len(filtered)} regional matches; index {index} is unavailable'
            )
        return next(
            component for position, component in enumerate(filtered)
            if position == index
        )
    if len(filtered) != 1:
        raise LocatorOrSyncError(
            f'expected one regional label {text!r} for {description or text}, '
            f'found {len(filtered)}'
        )
    return next(iter(filtered))


def touch_component(driver, component, description: str) -> None:
    """Tap an already grounded component with typed action failure."""
    try:
        driver.touch(component)
    except LOCATOR_EXCEPTIONS as exc:
        raise LocatorOrSyncError(
            f'required control could not be tapped: {description}: {exc}'
        ) from exc


def touch_text(driver, text: str, description: str = '') -> None:
    """Tap one unique public text/accessibility control."""
    label = description or text
    touch_component(driver, require_unique_text(driver, text, label), label)
