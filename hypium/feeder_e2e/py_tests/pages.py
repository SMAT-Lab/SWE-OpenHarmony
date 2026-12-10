# -*- coding: utf-8 -*-
"""
pages.py -- Page detection selectors + navigation for Feeder RSS Reader.

Design:
- PAGE_* constants: BY selectors used to assert "am I on page X?".
- go_to_*() functions: ALL navigation lives here. Tests import these instead
  of re-implementing taps/coords.

Navigation model (Feeder HMOS shell):
- The FEED LIST is the home base (pages/Index). Its hamburger menu opens the
  Navigation Drawer, the search icon opens the Search bar, the filter icon
  opens the Filter dropdown, the overflow icon opens the Overflow menu.
- ARTICLE READER is reached by tapping a feed item or via context menu.
- SEARCH FEED is reached via overflow -> "Add feed" or by sharing a URL.
- ADD FEED / EDIT FEED are reached from search results or overflow -> Edit feed.
- SETTINGS is reached via overflow -> Settings.
- DEVICE SYNC is reached via Settings -> "Device sync".
- TEXT SETTINGS is reached via Settings -> "Text settings".

Source of truth: spec page structure + expected English labels. No Android
ui_info captures are available. The implementation agent re-grounds selectors
against the real Harmony device dump in Phase 3.
"""
import time
from hypium import BY

from .failure_classification import LocatorOrSyncError, ShellContractBrokenError
from .labels import L
from .helpers import (UiDriver, exists_safe, wait_for_text, wait_for_any,
                      launch_app, find_row_with_label, tap_row_by_label,
                      tap_button, scroll_to_label, hdc_shell,
                      all_components_with_text,
                      BUNDLE, ABILITY)


# -------------------------------------------------------------------------
# Page-detection selectors (use these to assert current page)
# -------------------------------------------------------------------------

PAGE_FEED_LIST        = BY.text(L['toolbar_title_all_feeds'])
PAGE_SAVED_ARTICLES   = BY.text(L['toolbar_title_saved'])
PAGE_ARTICLE_READER   = BY.key('article_reader')       # will be re-grounded
PAGE_SEARCH_FEED      = BY.text(L['search_go'])
PAGE_ADD_FEED         = BY.text(L['edit_ok'])
PAGE_EDIT_FEED        = BY.text(L['edit_ok'])
PAGE_SETTINGS         = BY.text(L['setg_theme'])
PAGE_SYNC             = BY.text(L['sync_scan_code'])
PAGE_TEXT_SETTINGS    = BY.text(L['text_add_font'])
PAGE_DRAWER           = BY.text(L['drawer_all_feeds'])
PAGE_EMPTY_STATE      = BY.text(L['empty_nothing_to_read'])

PUBLIC_FIXTURE_ARTICLE_TITLE = 'AI breakthrough in language models'
PUBLIC_FIXTURE_FEED_TITLE = 'Tech News'


# -------------------------------------------------------------------------
# Navigation -- MAIN entry points
# -------------------------------------------------------------------------

def _wait_for_add_feed_screen(driver: UiDriver, timeout: float = 5.0) -> bool:
    """Return True when the Add/Search Feed page is actually visible."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        if exists_safe(driver, BY.key('search_go')) or \
           exists_safe(driver, BY.text(L['search_go'])):
            return True
        time.sleep(0.4)
    return False


def _click_component(driver: UiDriver, component, label: str) -> None:
    """Click a public component through uitest CLI to avoid RPC contention."""
    bounds = component.getBounds()
    x = (bounds.left + bounds.right) // 2
    y = (bounds.top + bounds.bottom) // 2
    output = hdc_shell(f'uitest uiInput click {x} {y}')
    normalized = output.lower().replace('no error', '')
    if 'error' in normalized or 'failed' in normalized:
        raise LocatorOrSyncError(f'cannot tap {label!r}: {output}')
    time.sleep(0.8)


def _require_keyed_control(driver: UiDriver, key: str):
    """Resolve a shell-published control or fail with the shell-contract type."""
    component = driver.find_component(BY.key(key))
    if component is None:
        raise ShellContractBrokenError(f'missing required public control key={key!r}')
    return component


def _require_destination(acknowledged: bool, action: str, destination: str) -> None:
    if not acknowledged:
        raise LocatorOrSyncError(
            f'{action} was delivered but destination was not acknowledged: {destination}'
        )


def _require_exact_row(driver: UiDriver, text: str, label: str, min_y: int = 0):
    """Resolve an exact spatial row, coalescing duplicate container/leaf nodes."""
    target = find_row_with_label(driver, text, min_y=min_y)
    if target is None:
        raise ShellContractBrokenError(
            f'missing required public row: {label}={text!r}'
        )
    return target


def _wait_for_text_absent(driver: UiDriver, text: str, timeout: float = 4.0) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        if not exists_safe(driver, BY.text(text)):
            return True
        time.sleep(0.4)
    return False


def _tap_overflow_add_feed(driver: UiDriver) -> bool:
    """Open overflow and tap Add feed; return whether the target page loaded."""
    if not open_overflow_menu(driver):
        return False
    add_item = driver.find_component(BY.text(L['overflow_add_feed']))
    if add_item is None:
        return False
    _click_component(driver, add_item, L['overflow_add_feed'])
    return _wait_for_add_feed_screen(driver, timeout=6)

def go_to_feed_list(driver: UiDriver) -> None:
    """Cold-start the app at the feed list (pages/Index)."""
    from .cleanup import clean_restart
    clean_restart(driver)
    # Wait for either the All Feeds title or the empty state
    wait_for_any(driver, [L['toolbar_title_all_feeds'], L['empty_nothing_to_read']],
                 timeout=8)


def go_to_drawer(driver: UiDriver) -> None:
    """Open the active drawer and expose its public feed rows.

    SideBarContainer keeps drawer-only text in the semantic tree while closed,
    so text existence cannot acknowledge the open state. Deliver the keyed
    hamburger action from the stable feed-list route, then expand the fixture
    tag groups so feed metadata assertions address active drawer rows.
    """
    if not exists_safe(driver, BY.text(L['toolbar_title_all_feeds'])) and \
       not exists_safe(driver, BY.text(L['empty_nothing_to_read'])):
        go_to_feed_list(driver)
    _tap_hamburger(driver)
    time.sleep(1.5)
    if not wait_for_text(driver, L['drawer_saved_articles'], timeout=5):
        raise LocatorOrSyncError('hamburger action did not expose the navigation drawer')
    for tag in ('Technology', 'Science'):
        if not exists_safe(driver, BY.text(tag)):
            continue
        # Retained SideBarContainer text cannot prove the active tag is expanded.
        # The shell publishes the child key only for the currently rendered row.
        child = 'Tech News' if tag == 'Technology' else 'Science Daily'
        child_key = f'drawer_feed_{child}'
        if not exists_safe(driver, BY.key(child_key)):
            row = find_row_with_label(driver, tag, min_y=250)
            if row is not None:
                _click_component(driver, row, f'drawer group {tag}')
            child_visible = False
            for _ in range(6):
                if exists_safe(driver, BY.key(child_key)):
                    child_visible = True
                    break
                time.sleep(0.25)
            # Some SideBarContainer revisions keep the inactive child key out of
            # the semantic tree even after the tag tap. This is optional setup
            # for tests that navigate to top-level drawer destinations; callers
            # selecting a feed still require that exact row themselves.
            if not child_visible:
                continue


def go_to_article_reader(driver: UiDriver) -> None:
    """Navigate to the Article Reader by tapping the first feed item."""
    go_to_feed_list(driver)
    open_first_article(driver)


def go_to_search_feed(driver: UiDriver) -> None:
    """Navigate to the Search Feed screen via overflow -> 'Add feed'."""
    go_to_feed_list(driver)
    if _tap_overflow_add_feed(driver):
        return
    raise LocatorOrSyncError(
        'Add feed was not reachable after opening the default feed-list overflow'
    )


def go_to_add_feed(driver: UiDriver) -> None:
    """Navigate to the Add Feed screen via overflow -> 'Add feed' -> search."""
    go_to_feed_list(driver)
    if _tap_overflow_add_feed(driver):
        return
    raise LocatorOrSyncError(
        'Add feed was not reachable after opening the default feed-list overflow'
    )


def go_to_edit_feed(driver: UiDriver) -> None:
    """Open the editor bound to the exact public Tech News fixture."""
    go_to_feed_list(driver)
    _require_destination(open_overflow_menu(driver), 'overflow_menu_button',
                         L['overflow_mark_all_read'])
    edit_item = driver.find_component(BY.text(L['overflow_edit_feed']))
    if edit_item is None:
        raise ShellContractBrokenError(
            f'missing required overflow action={L["overflow_edit_feed"]!r}'
        )
    _click_component(driver, edit_item, L['overflow_edit_feed'])
    if wait_for_text(driver, L['edit_ok'], timeout=3):
        return

    feed_row = _require_exact_row(
        driver, PUBLIC_FIXTURE_FEED_TITLE, 'edit feed row')
    _click_component(driver, feed_row, f'edit feed row {PUBLIC_FIXTURE_FEED_TITLE}')
    _require_destination(wait_for_text(driver, L['edit_ok'], timeout=5),
                         f'edit feed row {PUBLIC_FIXTURE_FEED_TITLE}', L['edit_ok'])


def go_to_settings(driver: UiDriver) -> None:
    """Navigate to the Settings screen via overflow -> 'Settings'."""
    go_to_feed_list(driver)
    open_overflow_menu(driver)
    settings_item = driver.find_component(BY.text(L['overflow_settings']))
    if settings_item is not None:
        b = settings_item.getBounds()
        driver.click((b.left + b.right) // 2, (b.top + b.bottom) // 2)
        time.sleep(2.0)
        wait_for_text(driver, L['setg_theme'], timeout=5)
    else:
        raise AssertionError(
            'SHELL_CONTRACT_BROKEN: Settings is not reachable from the default feed list'
        )


def go_to_sync_screen(driver: UiDriver) -> None:
    """Navigate to the Device Sync screen via Settings -> 'Device sync'."""
    go_to_settings(driver)
    if not scroll_to_label(driver, L['setg_device_sync'], max_swipes=6):
        raise AssertionError(
            'SHELL_CONTRACT_BROKEN: Device sync is not reachable from Settings'
        )
    row = driver.find_component(BY.key('settings_device_sync_row')) or \
          driver.find_component(BY.text(L['setg_device_sync']))
    if row is not None:
        b = row.getBounds()
        driver.click((b.left + b.right) // 2, (b.top + b.bottom) // 2)
        time.sleep(2.0)
        wait_for_text(driver, L['sync_scan_code'], timeout=5)
    else:
        raise AssertionError(
            'SHELL_CONTRACT_BROKEN: Device sync row is not actionable from Settings'
        )


def go_to_text_settings(driver: UiDriver) -> None:
    """Navigate to the Text Settings screen via Settings -> 'Text settings'."""
    go_to_settings(driver)
    if not scroll_to_label(driver, L['setg_text_settings'], max_swipes=4):
        raise AssertionError(
            'SHELL_CONTRACT_BROKEN: Text settings is not reachable from Settings'
        )
    row = driver.find_component(BY.key('settings_text_settings_row')) or \
          driver.find_component(BY.text(L['setg_text_settings']))
    if row is not None:
        b = row.getBounds()
        driver.click((b.left + b.right) // 2, (b.top + b.bottom) // 2)
        time.sleep(2.0)
        wait_for_text(driver, L['text_add_font'], timeout=5)
    else:
        raise AssertionError(
            'SHELL_CONTRACT_BROKEN: Text settings row is not actionable from Settings'
        )


def go_back(driver: UiDriver) -> None:
    """System back press -- closes dialogs/drawers/overlays."""
    driver.press_back()
    time.sleep(1.5)


# -------------------------------------------------------------------------
# Interaction helpers (feed list)
# -------------------------------------------------------------------------

def _tap_hamburger(driver: UiDriver) -> None:
    """Tap the shell-published navigation control through its live bounds."""
    hamburger = _require_keyed_control(driver, 'navigation_drawer_button')
    _click_component(driver, hamburger, 'navigation_drawer_button')


def open_overflow_menu(driver: UiDriver) -> bool:
    """Tap the three-dot overflow icon in the toolbar.

    Returns True if the overflow menu opened (first item visible).
    """
    overflow = _require_keyed_control(driver, 'overflow_menu_button')
    _click_component(driver, overflow, 'overflow_menu_button')
    acknowledged = wait_for_text(driver, L['overflow_mark_all_read'], timeout=4)
    _require_destination(acknowledged, 'overflow_menu_button',
                         L['overflow_mark_all_read'])
    return True


def open_filter_menu(driver: UiDriver) -> bool:
    """Tap the filter icon in the toolbar.

    Returns True if the filter dropdown opened.
    """
    filter_btn = _require_keyed_control(driver, 'filter_button')
    _click_component(driver, filter_btn, 'filter_button')
    acknowledged = wait_for_text(driver, L['filter_unread'], timeout=4)
    _require_destination(acknowledged, 'filter_button', L['filter_unread'])
    return True


def open_first_article(driver: UiDriver) -> None:
    """Open the unique exact public fixture article and acknowledge its reader route."""
    article = _require_exact_row(
        driver, PUBLIC_FIXTURE_ARTICLE_TITLE, 'article row')
    _click_component(driver, article, f'article row {PUBLIC_FIXTURE_ARTICLE_TITLE}')
    acknowledged = (
        wait_for_text(driver, PUBLIC_FIXTURE_ARTICLE_TITLE, timeout=5)
        and driver.find_component(BY.key('article_overflow_button')) is not None
    )
    _require_destination(acknowledged, f'article row {PUBLIC_FIXTURE_ARTICLE_TITLE}',
                         'article reader')


def long_press_first_feed_item(driver: UiDriver) -> bool:
    """Long-press the exact public fixture article and require its context menu."""
    article = find_row_with_label(driver, PUBLIC_FIXTURE_ARTICLE_TITLE)
    if article is None:
        raise ShellContractBrokenError(
            f'missing public fixture article row={PUBLIC_FIXTURE_ARTICLE_TITLE!r}'
        )
    bounds = article.getBounds()
    try:
        driver.long_click(
            ((bounds.left + bounds.right) // 2, (bounds.top + bounds.bottom) // 2),
            press_time=2,
        )
    except Exception as exc:
        raise LocatorOrSyncError(
            f'could not long-press public fixture article '
            f'{PUBLIC_FIXTURE_ARTICLE_TITLE!r}: {exc}'
        ) from exc
    acknowledged = bool(wait_for_text(driver, L['ctx_open_reader'], timeout=4))
    _require_destination(acknowledged, f'long-press {PUBLIC_FIXTURE_ARTICLE_TITLE}',
                         L['ctx_open_reader'])
    return True


def open_delete_feed_dialog(driver: UiDriver) -> bool:
    """Open the delete feed dialog via overflow -> 'Delete feed'.

    Returns True if the dialog appeared.
    """
    if not open_overflow_menu(driver):
        return False
    delete_item = driver.find_component(BY.text(L['overflow_delete_feed']))
    if delete_item is not None:
        b = delete_item.getBounds()
        driver.click((b.left + b.right) // 2, (b.top + b.bottom) // 2)
        time.sleep(1.5)
        return wait_for_text(driver, L['dialog_delete_feed_title'], timeout=4)
    return False


def open_edit_feed_selection_dialog(driver: UiDriver) -> bool:
    """Open the edit feed selection dialog via overflow -> 'Edit feed'
    (when multiple feeds are visible).

    Returns True if the dialog appeared.
    """
    if not open_overflow_menu(driver):
        return False
    edit_item = driver.find_component(BY.text(L['overflow_edit_feed']))
    if edit_item is not None:
        b = edit_item.getBounds()
        driver.click((b.left + b.right) // 2, (b.top + b.bottom) // 2)
        time.sleep(1.5)
        return wait_for_text(driver, L['dialog_edit_feed_title'], timeout=4)
    return False


def open_block_list_dialog(driver: UiDriver) -> bool:
    """Open the block list dialog from Settings screen.

    Returns True if the dialog appeared.
    """
    if not scroll_to_label(driver, L['setg_block_list'], max_swipes=4):
        return False
    row = driver.find_component(BY.text(L['setg_block_list']))
    if row is not None:
        b = row.getBounds()
        driver.click((b.left + b.right) // 2, (b.top + b.bottom) // 2)
        time.sleep(1.5)
        return wait_for_text(driver, L['dialog_block_list_title'], timeout=4)
    return False


def tap_fab(driver: UiDriver) -> bool:
    """Tap the floating action button (mark all as read checkmark).

    Returns True if the FAB was tapped.
    """
    fab = _require_keyed_control(driver, 'fab_mark_read')
    _click_component(driver, fab, 'fab_mark_read')
    return True


def open_article_overflow_menu(driver: UiDriver) -> bool:
    """Open the overflow menu in the Article Reader screen.

    Returns True if the menu appeared.
    """
    overflow = _require_keyed_control(driver, 'article_overflow_button')
    _click_component(driver, overflow, 'article_overflow_button')
    acknowledged = wait_for_text(driver, L['reader_share'], timeout=4)
    _require_destination(acknowledged, 'article_overflow_button', L['reader_share'])
    return True
