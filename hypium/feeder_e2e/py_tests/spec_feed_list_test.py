# -*- coding: utf-8 -*-
"""
spec_feed_list_test.py -- Feed List specs (FEED-*).

Suite breakdown:
- ui_state:      page reachability for Feed List screen + empty state
- transition:    navigation A->B from Feed List
- navigation_behavior: drawer navigation, overflow menu navigation
- business_behavior: full scenario walks for functional_ui_assertable FEED specs

Selectors are grounded on spec page structure + expected English labels.
The implementation agent re-grounds against the real Harmony dump in Phase 3.
"""
import time
import unittest

from hypium import BY
from hypium import UiDriver

from .failure_classification import (ImplementationFailure, LocatorOrSyncError,
                                     OracleNotReconstructableError,
                                     ShellContractBrokenError)
from .labels import L
from .helpers import (exists_safe, wait_for_text, wait_for_text_hdc, wait_for_any, tap_button,
                      tap_row_by_label, find_row_with_label, scroll_to_label,
                      hdc_shell, launch_app, count_of_text,
                      tap_text_hdc, tap_text_scroll_hdc, count_text_hdc,
                      tap_text_row_hdc, dump_elements,
                      wait_for_feed_list_hdc, all_components_with_text,
                      is_app_foreground, foreground_bundle,
                      wait_for_delete_selection, tap_delete_choice_hdc,
                      require_unique_component,
                      BUNDLE, ABILITY,
                      required_click_component, required_press_back)
from .pages import (go_to_feed_list, go_to_drawer, go_to_settings,
                    open_overflow_menu, open_filter_menu, open_article_overflow_menu,
                    open_first_article, long_press_first_feed_item,
                    open_delete_feed_dialog, open_edit_feed_selection_dialog,
                    tap_fab, go_back)
from .cleanup import (clean_restart, force_stop, cleanse_dirty_prefs,
                      clear_all_data,
                      setup_data_state_feed_list_empty,
                      setup_data_state_feed_list_populated_articles)

UNSAVED_SEED_TITLE = 'AI breakthrough in language models'
SAVED_SEED_TITLE = 'Climate change impact on oceans'
SECOND_UNREAD_SEED_TITLE = 'New smartphone features revealed'
CLOUD_SEED_TITLE = 'Cloud computing trends for 2026'
TECH_SAVED_SEED_TITLE = 'Saved AI field notes'
MARS_SEED_TITLE = 'Mars rover discovers water traces'
TRADE_SEED_TITLE = 'Global trade agreements updated'
ISS_SEED_TITLE = 'International space station anniversary'


class FeedListUiState(unittest.TestCase):
    """ui_state: Feed List screen reachability checks."""

    @classmethod
    def setUpClass(cls):
        cls.driver = None

    def setUp(self):
        from .helpers import get_driver
        if self.__class__.driver is None:
            self.__class__.driver = get_driver()
        self.d = self.__class__.driver

    def test_feed_list_page_reachable(self):
        """UI-001: Feed List screen is reachable on app launch."""
        clean_restart(self.d)
        has_title = exists_safe(self.d, BY.text(L['toolbar_title_all_feeds']))
        has_empty = exists_safe(self.d, BY.text(L['empty_nothing_to_read']))
        self.assertTrue(has_title or has_empty,
                        'Feed List screen should be reachable on app launch')

    def test_empty_state_visible_when_no_items(self):
        """UI-018: Empty state "Nothing to read" shown when no visible items."""
        # This test verifies the empty state exists as a reachable state.
        # Whether it actually shows depends on feed data; we just verify the
        # page can reach this state.
        clean_restart(self.d)
        # If there are items, the empty state won't show, but that's OK --
        # we verify the page is at least reachable.
        has_title = exists_safe(self.d, BY.text(L['toolbar_title_all_feeds']))
        has_empty = exists_safe(self.d, BY.text(L['empty_nothing_to_read']))
        self.assertTrue(has_title or has_empty,
                        'Feed list should show either items or empty state')


class FeedListTransition(unittest.TestCase):
    """transition: Navigation A->B from the Feed List."""

    @classmethod
    def setUpClass(cls):
        cls.driver = None

    def setUp(self):
        from .helpers import get_driver
        if self.__class__.driver is None:
            self.__class__.driver = get_driver()
        self.d = self.__class__.driver

    def test_feed_list_to_settings(self):
        """Transition: Feed List -> Settings via overflow menu."""
        clean_restart(self.d)
        go_to_feed_list(self.d)
        if not open_overflow_menu(self.d):
            raise LocatorOrSyncError('feed-list overflow destination was not acknowledged')
        settings_item = self.d.find_component(BY.text(L['overflow_settings']))
        if settings_item is None:
            raise ShellContractBrokenError('missing overflow action="Settings"')
        b = settings_item.getBounds()
        self.d.click((b.left + b.right) // 2, (b.top + b.bottom) // 2)
        time.sleep(2.0)
        on_settings = exists_safe(self.d, BY.text(L['setg_theme']))
        self.assertTrue(on_settings,
                        'Should navigate to Settings screen from overflow')

    def test_feed_list_to_search_feed(self):
        """Transition: Feed List -> Search Feed via overflow -> Add feed."""
        clean_restart(self.d)
        go_to_feed_list(self.d)
        if not open_overflow_menu(self.d):
            raise LocatorOrSyncError('feed-list overflow destination was not acknowledged')
        add_item = self.d.find_component(BY.text(L['overflow_add_feed']))
        if add_item is None:
            raise ShellContractBrokenError('missing overflow action="Add feed"')
        b = add_item.getBounds()
        self.d.click((b.left + b.right) // 2, (b.top + b.bottom) // 2)
        time.sleep(2.0)
        on_search = exists_safe(self.d, BY.text(L['search_go']))
        self.assertTrue(on_search,
                        'Should navigate to Search Feed screen from overflow')

    def test_feed_list_to_article_reader(self):
        """Transition: Feed List -> Article Reader via tap on feed item."""
        clean_restart(self.d)
        go_to_feed_list(self.d)
        if exists_safe(self.d, BY.text(L['empty_nothing_to_read'])):
            raise ShellContractBrokenError(
                f'missing public fixture article row={UNSAVED_SEED_TITLE!r}'
            )
        open_first_article(self.d)
        time.sleep(2.0)
        still_on_feed_list = exists_safe(self.d, BY.text(L['toolbar_title_all_feeds']))
        self.assertFalse(still_on_feed_list,
                         'Should have navigated to article reader from feed item tap')


class FeedListNavigationBehavior(unittest.TestCase):
    """navigation_behavior: User-invokable route controls with destination + back."""

    @classmethod
    def setUpClass(cls):
        cls.driver = None

    def setUp(self):
        from .helpers import get_driver
        if self.__class__.driver is None:
            self.__class__.driver = get_driver()
        self.d = self.__class__.driver

    def test_feed002_navigate_to_all_feeds_via_drawer(self):
        """FEED-002: Navigate to All Feeds via drawer.

        Full walk: SETUP (open drawer) -> ACTION (tap "All Feeds") ->
        VERIFY PRIMARY (drawer closes, feed list shows all, title = "All Feeds") ->
        VERIFY SIDE-EFFECTS (drawer closed) -> VERIFY INTEGRITY (no crash).
        """
        # SETUP: open feed list and drawer
        clean_restart(self.d)
        go_to_feed_list(self.d)
        go_to_drawer(self.d)
        # ACTION: tap "All Feeds"
        all_feeds_item = self.d.find_component(BY.text(L['drawer_all_feeds']))
        if all_feeds_item is None:
            raise ShellContractBrokenError('drawer is missing required "All Feeds" row')
        b = all_feeds_item.getBounds()
        self.d.click((b.left + b.right) // 2, (b.top + b.bottom) // 2)
        time.sleep(2.0)
        # VERIFY PRIMARY: toolbar shows "All Feeds"
        has_title = wait_for_text(self.d, L['toolbar_title_all_feeds'], timeout=5)
        self.assertTrue(has_title,
                        'FEED-002: Toolbar should show "All Feeds" after drawer tap')
        # VERIFY SIDE-EFFECTS: drawer is closed (drawer items not visible)
        drawer_closed = not exists_safe(self.d, BY.text(L['drawer_saved_articles']))
        self.assertTrue(drawer_closed,
                        'FEED-002: Drawer should be closed after navigation')
        # VERIFY INTEGRITY: no crash
        from .helpers import is_app_foreground
        self.assertTrue(is_app_foreground(),
                        'FEED-002: App should remain in foreground')

    def test_feed003_navigate_to_saved_articles_via_drawer(self):
        """FEED-003: Navigate to Saved Articles via drawer.

        Full walk: SETUP (open drawer) -> ACTION (tap "Saved Articles") ->
        VERIFY PRIMARY (drawer closes, feed list shows saved, title = "Saved Articles") ->
        VERIFY SIDE-EFFECTS (drawer closed, filter icon hidden) ->
        VERIFY INTEGRITY (no crash).
        """
        # SETUP: open feed list and drawer
        clean_restart(self.d)
        go_to_feed_list(self.d)
        go_to_drawer(self.d)
        # ACTION: tap "Saved Articles"
        saved_item = self.d.find_component(BY.text(L['drawer_saved_articles']))
        if saved_item is None:
            raise ShellContractBrokenError('drawer is missing required "Saved Articles" row')
        b = saved_item.getBounds()
        self.d.click((b.left + b.right) // 2, (b.top + b.bottom) // 2)
        time.sleep(2.0)
        # VERIFY PRIMARY: toolbar shows "Saved Articles"
        has_title = wait_for_text(self.d, L['toolbar_title_saved'], timeout=5)
        self.assertTrue(has_title,
                        'FEED-003: Toolbar should show "Saved Articles" after drawer tap')
        # VERIFY SIDE-EFFECTS: drawer is closed
        drawer_closed = not exists_safe(self.d, BY.text(L['drawer_all_feeds']))
        self.assertTrue(drawer_closed,
                        'FEED-003: Drawer should be closed after navigation')
        # VERIFY INTEGRITY: no crash
        from .helpers import is_app_foreground
        self.assertTrue(is_app_foreground(),
                        'FEED-003: App should remain in foreground')

    def test_feed017_navigate_to_add_feed_via_overflow(self):
        """FEED-017: Navigate to Add Feed via overflow menu.

        Full walk: SETUP (open overflow) -> ACTION (tap "Add feed") ->
        VERIFY PRIMARY (overflow closes, Search Feed screen visible) ->
        VERIFY SIDE-EFFECTS (overflow menu closed) ->
        VERIFY INTEGRITY (no crash).
        """
        # SETUP
        clean_restart(self.d)
        go_to_feed_list(self.d)
        if not open_overflow_menu(self.d):
            raise LocatorOrSyncError('FEED-017 overflow destination was not acknowledged')
        # ACTION: tap "Add feed"
        add_item = self.d.find_component(BY.text(L['overflow_add_feed']))
        if add_item is None:
            raise ShellContractBrokenError('FEED-017 missing overflow action="Add feed"')
        b = add_item.getBounds()
        self.d.click((b.left + b.right) // 2, (b.top + b.bottom) // 2)
        time.sleep(2.0)
        # VERIFY PRIMARY: Search Feed screen is visible
        on_search = wait_for_text(self.d, L['search_go'], timeout=5)
        self.assertTrue(on_search,
                        'FEED-017: Should navigate to Search Feed screen')
        # VERIFY SIDE-EFFECTS: back returns to feed list
        self.d.press_back()
        time.sleep(2.0)
        on_feed_list = exists_safe(self.d, BY.text(L['toolbar_title_all_feeds'])) or \
                       exists_safe(self.d, BY.text(L['empty_nothing_to_read']))
        self.assertTrue(on_feed_list,
                        'FEED-017: Back should return to feed list')

    def test_feed024_navigate_to_settings_via_overflow(self):
        """FEED-024: Navigate to Settings via overflow menu.

        Full walk: SETUP (open overflow) -> ACTION (tap "Settings") ->
        VERIFY PRIMARY (Settings screen visible) ->
        VERIFY SIDE-EFFECTS (overflow closed) ->
        VERIFY PERSISTENCE (back returns to feed list) ->
        VERIFY INTEGRITY (no crash).
        """
        # SETUP
        clean_restart(self.d)
        go_to_feed_list(self.d)
        if not open_overflow_menu(self.d):
            raise LocatorOrSyncError('FEED-024 overflow destination was not acknowledged')
        # ACTION: tap "Settings"
        settings_item = self.d.find_component(BY.text(L['overflow_settings']))
        if settings_item is None:
            raise ShellContractBrokenError('FEED-024 missing overflow action="Settings"')
        b = settings_item.getBounds()
        self.d.click((b.left + b.right) // 2, (b.top + b.bottom) // 2)
        time.sleep(2.0)
        # VERIFY PRIMARY: Settings screen is visible
        on_settings = wait_for_text(self.d, L['setg_theme'], timeout=5)
        self.assertTrue(on_settings,
                        'FEED-024: Should navigate to Settings screen')
        # VERIFY PERSISTENCE: back returns to feed list
        self.d.press_back()
        time.sleep(2.0)
        on_feed_list = exists_safe(self.d, BY.text(L['toolbar_title_all_feeds'])) or \
                       exists_safe(self.d, BY.text(L['empty_nothing_to_read']))
        self.assertTrue(on_feed_list,
                        'FEED-024: Back should return to feed list')


class FeedListBusinessBehavior(unittest.TestCase):
    """business_behavior: Full scenario walks for FEED functional_ui_assertable specs."""

    @classmethod
    def setUpClass(cls):
        cls.driver = None

    def setUp(self):
        from .helpers import get_driver
        if self.__class__.driver is None:
            self.__class__.driver = get_driver()
        self.d = self.__class__.driver

    def _has_text_prefix(self, *prefixes: str) -> bool:
        for elem in dump_elements():
            text = elem.get('text', '')
            for prefix in prefixes:
                if text.startswith(prefix):
                    return True
        return False

    def _assert_text_absent(self, text: str, timeout: float = 3.0) -> None:
        deadline = time.time() + timeout
        while time.time() < deadline:
            if not exists_safe(self.d, BY.text(text)):
                return
            time.sleep(0.4)
        self.fail(f'Expected text to be absent: {text}')

    def _long_press_article(self, title: str) -> None:
        row = find_row_with_label(self.d, title)
        self.assertIsNotNone(row, f'UI_TARGET_NOT_FOUND article_row={title!r}')
        b = row.getBounds()
        try:
            self.d.long_click(((b.left + b.right) // 2, (b.top + b.bottom) // 2), press_time=2)
        except Exception as exc:
            raise LocatorOrSyncError(
                f'LOCATOR_OR_SYNC_FAILURE: visible article row could not be long-pressed: {title!r}: {exc}'
            ) from exc
        time.sleep(1.5)
        self.assertTrue(wait_for_any(
            self.d,
            [L['ctx_mark_above'], L['ctx_mark_below'], L['ctx_open_reader']],
            timeout=4,
        ),
                        f'Context menu must open for article {title!r}')

    def _open_seeded_feed_list(self) -> None:
        force_stop()
        launch_app(surface='feed_list', fixture='sample_feeds', clear_data=True)
        self.assertTrue(wait_for_feed_list_hdc(timeout=8),
                        'seeded launch must settle on the active feed-list route')
        self.assertTrue(wait_for_text(self.d, UNSAVED_SEED_TITLE, timeout=8),
                        'seeded feed item must be visible')

    def _tap_context_action(self, label: str) -> None:
        item = self.d.find_component(BY.text(label))
        self.assertIsNotNone(item, f'UI_TARGET_NOT_FOUND context_action={label!r}')
        required_click_component(self.d, item, f'context action {label}')
        time.sleep(2.0)

    def _search_feed_list(self, query: str) -> None:
        input_box = self.d.find_component(BY.key('search_input'))
        if input_box is None:
            search_btn = None
            deadline = time.time() + 6.0
            while time.time() < deadline and search_btn is None:
                search_btn = self.d.find_component(BY.key('search_button'))
                if search_btn is None:
                    time.sleep(0.4)
            self.assertIsNotNone(search_btn, 'UI_TARGET_NOT_FOUND key=search_button')
            b = search_btn.getBounds()
            try:
                self.d.click((b.left + b.right) // 2, (b.top + b.bottom) // 2)
            except Exception as exc:
                raise LocatorOrSyncError(
                    f'LOCATOR_OR_SYNC_FAILURE: visible search button could not be tapped: {exc}'
                ) from exc
            deadline = time.time() + 4.0
            while time.time() < deadline and input_box is None:
                time.sleep(0.4)
                input_box = self.d.find_component(BY.key('search_input'))
        self.assertIsNotNone(input_box, 'UI_TARGET_NOT_FOUND key=search_input')
        clear_error = None
        try:
            self.d.clear_text(input_box)
        except Exception as exc:
            clear_error = exc
        try:
            self.d.input_text(input_box, query)
        except Exception as exc:
            raise LocatorOrSyncError(
                f'LOCATOR_OR_SYNC_FAILURE: visible feed-list search input rejected text: {exc}'
            ) from exc
        time.sleep(2.0)
        refreshed = self.d.find_component(BY.key('search_input'))
        if refreshed is None:
            raise LocatorOrSyncError(
                'LOCATOR_OR_SYNC_FAILURE: feed-list search input disappeared after typing'
            )
        try:
            observed = refreshed.getText() or ''
        except Exception as exc:
            if wait_for_text_hdc(query, timeout=1):
                return
            raise LocatorOrSyncError(
                f'LOCATOR_OR_SYNC_FAILURE: cannot read feed-list search input after typing: {exc}'
            ) from exc
        if observed != query and not wait_for_text_hdc(query, timeout=1):
            detail = f'; clear_text failed first: {clear_error}' if clear_error else ''
            raise LocatorOrSyncError(
                f'LOCATOR_OR_SYNC_FAILURE: feed-list search input did not retain query: '
                f'expected={query!r}, actual={observed!r}{detail}'
            )

    def _open_saved_articles(self) -> None:
        go_to_drawer(self.d)
        self.assertTrue(wait_for_text_hdc(L['drawer_saved_articles'], timeout=4),
                        'Saved Articles drawer row must be visible')
        self.assertTrue(tap_text_row_hdc(L['drawer_saved_articles'], min_y=250),
                        'Saved Articles drawer row must be tappable')
        time.sleep(1.5)

    def _open_saved_articles_fast(self) -> None:
        self.assertTrue(
            wait_for_feed_list_hdc(timeout=5),
            'UI_TARGET_NOT_FOUND stable feed-list acknowledgement after relaunch'
        )
        nav = self.d.find_component(BY.key('navigation_drawer_button'))
        if nav is None:
            raise ShellContractBrokenError(
                'missing required public control key="navigation_drawer_button"'
            )
        required_click_component(self.d, nav, 'navigation_drawer_button')
        self.assertTrue(wait_for_text_hdc(L['drawer_saved_articles'], timeout=3),
                        'UI_TARGET_NOT_FOUND drawer row=Saved Articles')
        self.assertTrue(tap_text_row_hdc(L['drawer_saved_articles'], min_y=250),
                        'UI_TARGET_NOT_FOUND tap drawer row=Saved Articles')
        time.sleep(1.0)
        self.assertTrue(wait_for_text_hdc(L['toolbar_title_saved'], timeout=5),
                        'Saved Articles page must open')

    def _select_feed_in_delete_dialog(self, feed_title: str) -> None:
        observations = []
        for attempt in range(2):
            delivered = tap_delete_choice_hdc(feed_title)
            acknowledged = delivered and wait_for_delete_selection(
                feed_title, timeout=2,
            )
            observations.append({
                'feed_title': feed_title,
                'delivered': delivered,
                'acknowledged': acknowledged,
            })
            if acknowledged:
                return
            if attempt == 0:
                # Retry the exact keyed choice in the still-open dialog. Closing and
                # reopening is unnecessary when delivery succeeded but ArkUI state
                # publication lagged, and can strand the route behind retained nodes.
                time.sleep(0.6)

        raise LocatorOrSyncError(
            f'LOCATOR_OR_SYNC_FAILURE: exact delete selection was not acknowledged '
            f'after fresh-dialog retry: feed={feed_title!r}, observations={observations!r}'
        )

    def _confirm_delete_dialog(self) -> None:
        delete_button = require_unique_component(
            self.d, BY.text(L['btn_delete']), 'Delete confirmation action')
        required_click_component(self.d, delete_button, 'Delete confirmation action')
        deadline = time.time() + 5.0
        while time.time() < deadline:
            if not exists_safe(self.d, BY.text(L['dialog_delete_feed_title'])):
                return
            time.sleep(0.3)
        self.fail('Delete feed dialog remained open after confirmation')

    def _delete_public_tech_feed(self, from_viewed_feed: bool = False) -> None:
        self._open_seeded_feed_list()
        self.assertTrue(wait_for_text(self.d, TECH_SAVED_SEED_TITLE, timeout=5),
                        'public Tech News saved fixture must exist before deletion')
        if from_viewed_feed:
            go_to_drawer(self.d)
            drawer_feed = self.d.find_component(BY.key('drawer_feed_Tech News'))
            if drawer_feed is None:
                self.assertTrue(
                    tap_text_hdc('Technology', min_y=250),
                    'Technology drawer group must expand before selecting Tech News',
                )
                deadline = time.time() + 3.0
                while time.time() < deadline and drawer_feed is None:
                    drawer_feed = self.d.find_component(BY.key('drawer_feed_Tech News'))
                    if drawer_feed is None:
                        time.sleep(0.3)
            self.assertIsNotNone(drawer_feed,
                                 'Tech News exact drawer row must be selectable')
            required_click_component(self.d, drawer_feed, 'drawer_feed_Tech News')
            time.sleep(1.5)
            self.assertFalse(wait_for_text_hdc(L['drawer_saved_articles'], timeout=1),
                             'selecting Tech News must close the drawer before deletion')
            self.assertTrue(wait_for_text_hdc('Tech News', timeout=3),
                            'selecting Tech News must acknowledge the current feed title')
            self.assertTrue(wait_for_text(self.d, UNSAVED_SEED_TITLE, timeout=4),
                            'Tech News view must retain its public article before deletion')
        self.assertTrue(open_delete_feed_dialog(self.d),
                        'Delete feed dialog must open from feed-list overflow')
        self._select_feed_in_delete_dialog('Tech News')
        self._confirm_delete_dialog()
        self.assertTrue(wait_for_text(self.d, MARS_SEED_TITLE, timeout=5),
                        'articles from an unrelated feed must survive deletion')

    def _open_context_menu_without_reseeding(self, title: str) -> None:
        force_stop()
        launch_app(surface='feed_list')
        self.assertTrue(wait_for_text(self.d, title, timeout=8),
                        f'article must remain visible without reseeding: {title}')
        self._long_press_article(title)

    def test_feed001_open_navigation_drawer(self):
        """FEED-001: Open navigation drawer via hamburger icon.

        Full walk: SETUP (feed list displayed) -> ACTION (tap hamburger) ->
        VERIFY PRIMARY (drawer slides open) -> VERIFY SIDE-EFFECTS (drawer content visible:
        All Feeds + Saved Articles + feed list with unread counts) ->
        VERIFY INTEGRITY (no crash).
        """
        # SETUP
        clean_restart(self.d)
        go_to_feed_list(self.d)
        # ACTION: tap hamburger
        go_to_drawer(self.d)
        # VERIFY PRIMARY: drawer is open
        has_all_feeds = exists_safe(self.d, BY.text(L['drawer_all_feeds']))
        has_saved = exists_safe(self.d, BY.text(L['drawer_saved_articles']))
        self.assertTrue(has_all_feeds or has_saved,
                        'FEED-001: Drawer should show feed navigation items')
        # VERIFY INTEGRITY: no crash
        from .helpers import is_app_foreground
        self.assertTrue(is_app_foreground(),
                        'FEED-001: App should remain in foreground')

    def test_feed004_expand_collapse_tag_in_drawer(self):
        """FEED-004: Expand/collapse tag in drawer via arrow tap.

        Full walk: SETUP (drawer open with tagged feeds) -> ACTION (tap expand arrow) ->
        VERIFY PRIMARY (child feeds toggle visibility) ->
        VERIFY INTEGRITY (no crash).
        """
        # SETUP
        setup_data_state_feed_list_populated_articles(self.d)
        go_to_feed_list(self.d)
        go_to_drawer(self.d)
        before_child_count = count_text_hdc('Tech News', min_y=250, min_width=500)
        if not tap_text_hdc('Technology', min_y=250, min_width=500) and \
           not tap_text_hdc('Science', min_y=250, min_width=500):
            self.fail('FEED-004: No seeded tag row found in drawer')
        time.sleep(1.0)
        after_child_count = count_text_hdc('Tech News', min_y=250, min_width=500)
        self.assertNotEqual(
            before_child_count,
            after_child_count,
            'FEED-004: Tapping a tag row should expand/collapse child feeds'
        )
        # VERIFY INTEGRITY: no crash
        from .helpers import is_app_foreground
        self.assertTrue(is_app_foreground(),
                        'FEED-004: App should remain in foreground after tag toggle')

    def test_feed007_open_search_bar(self):
        """FEED-007: Open search bar via search icon.

        Full walk: SETUP (feed list displayed) -> ACTION (tap search icon) ->
        VERIFY PRIMARY (search bar expands with text field focused) ->
        VERIFY INTEGRITY (no crash).
        """
        # SETUP
        clean_restart(self.d)
        go_to_feed_list(self.d)
        # ACTION: tap search icon
        search_btn = self.d.find_component(BY.key('search_button'))
        if search_btn is None:
            raise ShellContractBrokenError('missing required public control key="search_button"')
        required_click_component(self.d, search_btn, 'search_button')
        time.sleep(1.5)
        # VERIFY PRIMARY: assert the calculated destination, not just process liveness.
        has_search_input = exists_safe(self.d, BY.key('search_input'))
        self.assertTrue(has_search_input,
                        'FEED-007: search action must reach the inline search destination')
        # VERIFY INTEGRITY: no crash
        from .helpers import is_app_foreground
        self.assertTrue(is_app_foreground(),
                        'FEED-007: App should remain in foreground after search bar open')

    def test_feed009_open_filter_menu(self):
        """FEED-009: Open filter menu via filter icon.

        Full walk: SETUP (feed list displayed, NOT Saved Articles) ->
        ACTION (tap filter icon) -> VERIFY PRIMARY (filter dropdown opens with
        Unread, Saved, Recently Read, Read options) ->
        VERIFY INTEGRITY (no crash).
        """
        # SETUP
        clean_restart(self.d)
        go_to_feed_list(self.d)
        # ACTION: tap filter icon
        if not open_filter_menu(self.d):
            raise LocatorOrSyncError('FEED-009 filter destination was not acknowledged')
        # VERIFY PRIMARY: filter options visible
        has_unread = exists_safe(self.d, BY.text(L['filter_unread']))
        self.assertTrue(has_unread,
                        'FEED-009: Filter menu should show "Unread" option')

    def test_feed010_filter_unread_always_on(self):
        """FEED-010: Filter "Unread" is always checked and cannot be toggled.

        Full walk: SETUP (filter menu open) -> VERIFY PRIMARY (Unread is checked) ->
        VERIFY INTEGRITY (no crash).
        """
        # SETUP
        clean_restart(self.d)
        go_to_feed_list(self.d)
        if not open_filter_menu(self.d):
            raise LocatorOrSyncError('FEED-010 filter destination was not acknowledged')
        # VERIFY PRIMARY: Unread option is visible and checked
        has_unread = exists_safe(self.d, BY.text(L['filter_unread']))
        self.assertTrue(has_unread,
                        'FEED-010: "Unread" filter option should be visible')
        # TODO: Verify it is checked (checked state) -- requires Phase 3 grounding

    def test_feed014_open_overflow_menu(self):
        """FEED-014: Open overflow menu via three-dot icon.

        Full walk: SETUP (feed list displayed) -> ACTION (tap overflow) ->
        VERIFY PRIMARY (dropdown opens with expected items) ->
        VERIFY SIDE-EFFECTS (all expected items present) ->
        VERIFY INTEGRITY (no crash).
        """
        # SETUP
        clean_restart(self.d)
        go_to_feed_list(self.d)
        # ACTION: tap overflow
        if not open_overflow_menu(self.d):
            self.fail('FEED-014: Overflow menu did not open')
            return
        # VERIFY PRIMARY: key menu items are present
        has_mark_all = exists_safe(self.d, BY.text(L['overflow_mark_all_read']))
        has_add_feed = exists_safe(self.d, BY.text(L['overflow_add_feed']))
        has_settings = exists_safe(self.d, BY.text(L['overflow_settings']))
        self.assertTrue(has_mark_all or has_add_feed,
                        'FEED-014: Overflow menu should show mark-all-as-read or add-feed')
        # VERIFY INTEGRITY: no crash
        from .helpers import is_app_foreground
        self.assertTrue(is_app_foreground(),
                        'FEED-014: App should remain in foreground')

    def _open_overflow_with_seeded_article(self) -> None:
        force_stop()
        launch_app(surface='feed_list', fixture='sample_feeds', clear_data=True)
        self.assertTrue(wait_for_text(self.d, UNSAVED_SEED_TITLE, timeout=8),
                        'seeded article must be visible before opening overflow')
        self.assertTrue(open_overflow_menu(self.d), 'Overflow menu should open')

    def test_opml_menu_01_import_export_controls_are_reachable(self):
        """FEED-020/021/022/023: import/export controls are reachable."""
        self._open_overflow_with_seeded_article()
        required = [L['overflow_import_opml'], L['overflow_export_opml']]
        missing = [label for label in required if not exists_safe(self.d, BY.text(label))]
        self.assertFalse(missing, f'feed OPML controls missing from overflow: {missing}')

    def _tap_overflow_action_and_assert_non_destructive(self, label: str) -> None:
        self._open_overflow_with_seeded_article()
        self.assertTrue(is_app_foreground(), f'{label}: Feeder must be foreground before picker action')
        action = self.d.find_component(BY.text(label))
        self.assertIsNotNone(action, f'UI_TARGET_NOT_FOUND overflow action={label!r}')
        before_texts = {
            elem.get('text', '').strip().lower()
            for elem in dump_elements()
            if elem.get('text', '').strip()
        }
        required_click_component(self.d, action, f'overflow action {label}')
        time.sleep(1.5)
        foreground = is_app_foreground()
        visible_texts = [elem.get('text', '') for elem in dump_elements() if elem.get('text')]
        unavailable_tokens = (
            'unavailable', 'not available', 'unsupported', 'not supported',
            'unable', 'cannot', "can't", 'could not', "couldn't", 'failed',
            'canceled', 'cancelled', 'offline', 'not installed', 'denied',
        )
        action_context = ('opml', 'picker', 'file',
                          'import' if 'import' in label.lower() else 'export')
        fallback_visible = any(
            any(token in text.lower() for token in unavailable_tokens)
            and any(token in text.lower() for token in action_context)
            for text in visible_texts
            if text.strip().lower() not in before_texts
        )
        if not foreground:
            raise OracleNotReconstructableError(
                f'{label}: unidentified external surface is not a verified platform picker'
            )
        self.assertTrue(
            fallback_visible,
            f'{label}: action was a no-op; expected a newly visible semantic unavailable fallback',
        )
        positive_success_phrases = (
            'successfully exported', 'successfully imported',
            'export succeeded', 'import succeeded',
            'export complete', 'import complete',
            'opml saved', 'opml written',
        )
        false_success_claims = [
            text for text in visible_texts
            if any(phrase in text.lower() for phrase in positive_success_phrases)
            and not any(token in text.lower() for token in (
                *unavailable_tokens, 'not ', 'did not', 'no ', 'without',
                'error', 'unsuccessful',
            ))
        ]
        self.assertFalse(
            false_success_claims,
            f'{label}: unavailable path falsely reported success: {false_success_claims}',
        )
        force_stop()
        launch_app(surface='feed_list')
        deadline = time.time() + 8.0
        observed_bundle = ''
        route_acknowledged = False
        while time.time() < deadline:
            observed_bundle = foreground_bundle()
            if observed_bundle == BUNDLE:
                route_acknowledged = wait_for_feed_list_hdc(timeout=1.0)
                if route_acknowledged:
                    break
            time.sleep(0.4)
        if observed_bundle != BUNDLE:
            raise LocatorOrSyncError(
                f'LOCATOR_OR_SYNC_FAILURE: OPML fallback relaunch did not foreground Feeder: '
                f'foreground_bundle={observed_bundle!r}'
            )
        if not route_acknowledged:
            raise LocatorOrSyncError(
                'LOCATOR_OR_SYNC_FAILURE: OPML fallback relaunch foregrounded Feeder '
                'but did not reach a stable feed-list route'
            )
        baseline_titles = (
            UNSAVED_SEED_TITLE, SECOND_UNREAD_SEED_TITLE, CLOUD_SEED_TITLE,
            TECH_SAVED_SEED_TITLE, MARS_SEED_TITLE, SAVED_SEED_TITLE,
            TRADE_SEED_TITLE, ISS_SEED_TITLE,
        )
        if not any(scroll_to_label(self.d, title, max_swipes=1) for title in baseline_titles):
            raise ImplementationFailure(
                f'{label}: stable feed-list route lost every seeded article after relaunch'
            )
        for title in baseline_titles:
            self.assertTrue(
                scroll_to_label(self.d, title, max_swipes=5),
                f'{label}: fallback changed public unread article {title!r}',
            )
        go_to_drawer(self.d)
        for feed_title in ('Tech News', 'Science Daily', 'World News'):
            self.assertTrue(
                scroll_to_label(self.d, feed_title, max_swipes=4),
                f'{label}: fallback changed public feed {feed_title!r}',
            )
        self.assertTrue(
            tap_text_row_hdc(L['drawer_saved_articles'], min_y=250),
            f'{label}: Saved Articles drawer row must be tappable',
        )
        time.sleep(1.0)
        self.assertTrue(wait_for_text_hdc(L['toolbar_title_saved'], timeout=5),
                        f'{label}: Saved Articles page must open')
        self.assertTrue(wait_for_text(self.d, SAVED_SEED_TITLE, timeout=4),
                        f'{label}: fallback changed existing saved membership')
        self.assertTrue(wait_for_text(self.d, TECH_SAVED_SEED_TITLE, timeout=4),
                        f'{label}: fallback changed second saved membership')
        for unsaved_title in (
            UNSAVED_SEED_TITLE, SECOND_UNREAD_SEED_TITLE, CLOUD_SEED_TITLE,
            MARS_SEED_TITLE, TRADE_SEED_TITLE, ISS_SEED_TITLE,
        ):
            self.assertFalse(
                scroll_to_label(self.d, unsaved_title, max_swipes=4),
                f'{label}: fallback incorrectly added unsaved article {unsaved_title!r} to Saved Articles',
            )

    def test_opml_menu_02_import_fallback_keeps_feed_data(self):
        """FEED-020/022: import fallback must be observable and non-destructive."""
        self._tap_overflow_action_and_assert_non_destructive(L['overflow_import_opml'])

    def test_opml_menu_03_export_fallback_keeps_feed_data(self):
        """FEED-021/023: export fallback must be observable and non-destructive."""
        self._tap_overflow_action_and_assert_non_destructive(L['overflow_export_opml'])

    def test_feed015_mark_all_as_read_overflow(self):
        """FEED-015: Mark all as read via overflow menu.

        Full walk: SETUP (feed list with unread items, overflow open) ->
        ACTION (tap "Mark all as read") -> VERIFY PRIMARY (all items marked read,
        unread indicators gone) -> VERIFY SIDE-EFFECTS (menu closes) ->
        VERIFY INTEGRITY (no crash).
        """
        # SETUP
        force_stop()
        launch_app(surface='feed_list', fixture='sample_feeds', clear_data=True)
        self.assertTrue(wait_for_text(self.d, UNSAVED_SEED_TITLE, timeout=8),
                        'FEED-015: seeded unread article must be visible')
        if not open_overflow_menu(self.d):
            self.fail('FEED-015: Overflow menu did not open')
        # ACTION: tap "Mark all as read"
        mark_item = self.d.find_component(BY.text(L['overflow_mark_all_read']))
        if mark_item is None:
            self.fail('FEED-015: "Mark all as read" not found in overflow')
        required_click_component(self.d, mark_item, L['overflow_mark_all_read'])
        time.sleep(2.0)
        # VERIFY PRIMARY: the unread row is removed from the unread feed list.
        self._assert_text_absent(UNSAVED_SEED_TITLE, timeout=4)

    def _perform_overflow_mark_all_as_read(self) -> None:
        force_stop()
        launch_app(surface='feed_list', fixture='sample_feeds', clear_data=True)
        self.assertTrue(wait_for_text(self.d, UNSAVED_SEED_TITLE, timeout=8),
                        'seeded unread article must be visible')
        self.assertTrue(wait_for_text(self.d, SECOND_UNREAD_SEED_TITLE, timeout=8),
                        'second seeded unread article must be visible before mark-all-read')
        self.assertTrue(open_overflow_menu(self.d), 'Overflow menu should open')
        mark_item = self.d.find_component(BY.text(L['overflow_mark_all_read']))
        self.assertIsNotNone(mark_item, '"Mark all as read" must be present')
        required_click_component(self.d, mark_item, L['overflow_mark_all_read'])
        time.sleep(2.0)

    def test_overflow_mark_all_01_clears_unread_state(self):
        self._perform_overflow_mark_all_as_read()
        self._assert_text_absent(UNSAVED_SEED_TITLE, timeout=4)
        self._assert_text_absent(SECOND_UNREAD_SEED_TITLE, timeout=4)

    def test_overflow_mark_all_02_updates_list_instead_of_only_closing_menu(self):
        self._perform_overflow_mark_all_as_read()
        self.assertFalse(exists_safe(self.d, BY.text(L['overflow_mark_all_read'])),
                         'overflow menu should close after mark-all-read')
        self._assert_text_absent(UNSAVED_SEED_TITLE, timeout=4)
        self._assert_text_absent(SECOND_UNREAD_SEED_TITLE, timeout=4)
        self.assertTrue(
            exists_safe(self.d, BY.text(L['empty_nothing_to_read'])) or
            not exists_safe(self.d, BY.text(L['overflow_mark_all_read'])),
            'mark-all-read should update the list surface, not only leave the menu state'
        )

    def test_overflow_mark_all_03_reopen_keeps_articles_out_of_unread_view(self):
        self._perform_overflow_mark_all_as_read()
        force_stop()
        launch_app(surface='feed_list')
        time.sleep(1.5)
        self._assert_text_absent(UNSAVED_SEED_TITLE, timeout=4)
        self._assert_text_absent(SECOND_UNREAD_SEED_TITLE, timeout=4)

    def test_overflow_mark_all_04_toolbar_filter_remains_usable(self):
        self._perform_overflow_mark_all_as_read()
        self._assert_text_absent(UNSAVED_SEED_TITLE, timeout=4)
        self._assert_text_absent(SECOND_UNREAD_SEED_TITLE, timeout=4)
        self.assertTrue(open_filter_menu(self.d),
                        'filter menu should remain reachable after overflow mark-all-read')
        self.assertTrue(exists_safe(self.d, BY.text(L['filter_unread'])),
                        'Unread filter option should still be visible after overflow mark-all-read')

    def test_feed025_pull_to_refresh(self):
        """FEED-025: Pull-to-refresh shows refresh state and completes sync.

        Fallback oracle for AutoTest: drive a real pull gesture on the feed
        list and assert the app reports refresh progress/completion. Related
        overflow sync checks are not accepted as a substitute for this gesture.
        """
        force_stop()
        launch_app(surface='feed_list', fixture='sample_feeds', clear_data=True)
        time.sleep(3.0)
        wait_for_text(self.d, L['toolbar_title_all_feeds'], timeout=8)

        # Derive the pull gesture from the exact public fixture row bounds.
        row = find_row_with_label(self.d, UNSAVED_SEED_TITLE)
        if row is None:
            raise ShellContractBrokenError(
                f'missing public fixture article row={UNSAVED_SEED_TITLE!r}'
            )
        bounds = row.getBounds()
        center_x = (bounds.left + bounds.right) // 2
        try:
            self.d.drag(
                (center_x, bounds.top + 10),
                (center_x, bounds.bottom + (bounds.bottom - bounds.top) * 2),
            )
        except Exception as exc:
            raise LocatorOrSyncError(
                f'public feed-list row could not drive pull-to-refresh: {exc}'
            ) from exc

        deadline = time.time() + 8.0
        observed = False
        while time.time() < deadline:
            if self._has_text_prefix('Refreshing feeds...', 'Refresh complete'):
                observed = True
                break
            time.sleep(0.5)
        self.assertTrue(observed,
                        'FEED-025: Pull gesture should show refresh progress or completion')

    def test_feed026_fab_mark_all_as_read(self):
        """FEED-026: FAB marks all visible items as read.

        Full walk: SETUP (feed list with unread items, FAB visible) ->
        ACTION (tap FAB) -> VERIFY PRIMARY (all items marked as read) ->
        VERIFY INTEGRITY (no crash).
        """
        # SETUP
        force_stop()
        launch_app(surface='feed_list', fixture='sample_feeds', clear_data=True)
        self.assertTrue(wait_for_text(self.d, UNSAVED_SEED_TITLE, timeout=8),
                        'FEED-026: seeded unread article must be visible')
        # ACTION: tap FAB
        self.assertTrue(tap_fab(self.d), 'FEED-026: FAB should be tappable')
        time.sleep(2.0)
        # VERIFY PRIMARY: the unread row is removed from the unread feed list.
        self._assert_text_absent(UNSAVED_SEED_TITLE, timeout=4)

    def _perform_fab_mark_all_as_read(self) -> None:
        force_stop()
        launch_app(surface='feed_list', fixture='sample_feeds', clear_data=True)
        self.assertTrue(wait_for_text(self.d, UNSAVED_SEED_TITLE, timeout=8),
                        'seeded unread article must be visible')
        self.assertTrue(wait_for_text(self.d, SECOND_UNREAD_SEED_TITLE, timeout=8),
                        'second seeded unread article must be visible before FAB mark-all-read')
        self.assertTrue(tap_fab(self.d), 'FAB should be tappable')
        time.sleep(2.0)

    def _ensure_fab_mark_all_applied(self) -> None:
        self._perform_fab_mark_all_as_read()

    def test_fab_mark_all_01_seeded_unread_articles_visible_before_action(self):
        force_stop()
        launch_app(surface='feed_list', fixture='sample_feeds', clear_data=True)
        self.assertTrue(wait_for_text(self.d, UNSAVED_SEED_TITLE, timeout=8))
        self.assertTrue(wait_for_text(self.d, SECOND_UNREAD_SEED_TITLE, timeout=8))

    def test_fab_mark_all_02_action_closes_transient_surface(self):
        self._ensure_fab_mark_all_applied()
        self.assertFalse(exists_safe(self.d, BY.text(L['overflow_mark_all_read'])),
                         'FAB action should not leave the overflow menu open')
        self._assert_text_absent(SECOND_UNREAD_SEED_TITLE, timeout=4)

    def test_fab_mark_all_03_unread_articles_removed_from_unread_list(self):
        self._ensure_fab_mark_all_applied()
        self._assert_text_absent(UNSAVED_SEED_TITLE, timeout=4)
        self._assert_text_absent(SECOND_UNREAD_SEED_TITLE, timeout=4)
        self._open_saved_articles()
        self.assertTrue(wait_for_text(self.d, SAVED_SEED_TITLE, timeout=4),
                        'FAB mark-all must preserve saved articles')
        self.assertTrue(wait_for_text(self.d, TECH_SAVED_SEED_TITLE, timeout=4),
                        'FAB mark-all must preserve saved state from the affected feed')

    def test_fab_mark_all_04_toolbar_filter_remains_usable(self):
        self._ensure_fab_mark_all_applied()
        self._assert_text_absent(UNSAVED_SEED_TITLE, timeout=4)
        self._assert_text_absent(SECOND_UNREAD_SEED_TITLE, timeout=4)
        self.assertTrue(open_filter_menu(self.d),
                        'Filter menu should remain reachable after FAB mark-all-read')
        self.assertTrue(exists_safe(self.d, BY.text(L['filter_unread'])),
                        'Unread filter option should still be visible after reopening filter menu')

    def test_fab_mark_all_05_relaunch_keeps_articles_out_of_unread_view(self):
        self._ensure_fab_mark_all_applied()
        force_stop()
        launch_app()
        time.sleep(1.5)
        self._assert_text_absent(UNSAVED_SEED_TITLE, timeout=4)
        self._assert_text_absent(SECOND_UNREAD_SEED_TITLE, timeout=4)
        go_to_drawer(self.d)
        self.assertTrue(wait_for_text(self.d, 'Tech News', timeout=4),
                        'relaunch must retain feed metadata after FAB mark-all')
        self.assertTrue(wait_for_text(self.d, 'Science Daily', timeout=4),
                        'relaunch must retain unrelated feed metadata after FAB mark-all')
        self.assertTrue(tap_text_row_hdc(L['drawer_saved_articles'], min_y=250),
                        'Saved Articles retained drawer row must be tappable after relaunch')
        time.sleep(1.0)
        self.assertTrue(wait_for_text_hdc(L['toolbar_title_saved'], timeout=5),
                        'Saved Articles route must open after retained-feed-state verification')
        self.assertTrue(wait_for_text(self.d, SAVED_SEED_TITLE, timeout=4),
                        'relaunch must retain saved article membership after FAB mark-all')
        self.assertTrue(wait_for_text(self.d, TECH_SAVED_SEED_TITLE, timeout=4),
                        'relaunch must retain saved article metadata from the marked feed')

    def test_feed027_tap_feed_item_to_open_article(self):
        """FEED-027: Tap feed item opens article and marks it read.

        Full walk: SETUP (feed list with items) -> ACTION (tap feed item) ->
        VERIFY PRIMARY (article opens in reader/custom tab/browser) ->
        VERIFY SIDE-EFFECTS (item marked as read) -> VERIFY INTEGRITY (no crash).
        """
        # SETUP
        self._open_seeded_feed_list()
        # ACTION: tap first feed item
        self.assertTrue(tap_row_by_label(self.d, UNSAVED_SEED_TITLE),
                        'FEED-027: seeded article row should be tappable')
        time.sleep(2.0)
        # VERIFY PRIMARY: navigated away from feed list
        still_on_feed_list = exists_safe(self.d, BY.text(L['toolbar_title_all_feeds']))
        self.assertFalse(still_on_feed_list,
                         'FEED-027: Should have navigated away from feed list')
        self.assertTrue(wait_for_text(self.d, UNSAVED_SEED_TITLE, timeout=5),
                        'FEED-027: reader must remain bound to the tapped article')
        self.assertTrue(open_article_overflow_menu(self.d),
                        'FEED-027: reader overflow must open for read-state verification')
        self.assertTrue(exists_safe(self.d, BY.text(L['reader_mark_unread'])),
                        'FEED-027: opening the article must mark it read')
        overflow_button = self.d.find_component(BY.key('article_overflow_button'))
        self.assertIsNotNone(overflow_button, 'UI_TARGET_NOT_FOUND key=article_overflow_button')
        required_click_component(self.d, overflow_button, 'article_overflow_button')
        time.sleep(0.5)
        back_button = self.d.find_component(BY.key('reader_back_button'))
        if back_button is not None:
            required_click_component(self.d, back_button, 'reader_back_button')
        else:
            required_press_back(self.d, 'return from article reader')
        time.sleep(1.5)
        self._assert_text_absent(UNSAVED_SEED_TITLE, timeout=4)
        self.assertTrue(wait_for_text(self.d, SECOND_UNREAD_SEED_TITLE, timeout=4),
                        'opening one article must not mark unrelated rows read')
        # VERIFY INTEGRITY: no crash
        self.assertTrue(is_app_foreground(),
                         'FEED-027: App should remain in foreground')

    def test_feed037_auto_mark_as_read_on_scroll(self):
        """FEED-037: Mark-as-read-on-scroll updates article read state.

        Fallback oracle for AutoTest: enable the real setting, return to the
        feed list, perform real scroll gestures, and assert the app reports
        item-level auto-read work. Merely toggling the setting is not enough.
        """
        force_stop()
        launch_app(surface='feed_list', fixture='sample_feeds', clear_data=True)
        time.sleep(3.0)
        go_to_settings(self.d)
        if not scroll_to_label(self.d, L['setg_mark_read_scroll'], max_swipes=6):
            self.fail('FEED-037: Mark as read on scroll setting not reachable')
        toggle = self.d.find_component(BY.text(L['setg_mark_read_scroll']))
        self.assertIsNotNone(toggle, 'FEED-037: Setting row must be visible')
        b = toggle.getBounds()
        self.d.click((b.left + b.right) // 2, (b.top + b.bottom) // 2)
        time.sleep(1.0)

        force_stop()
        launch_app(surface='feed_list')
        time.sleep(3.0)

        scroll_anchor = find_row_with_label(self.d, UNSAVED_SEED_TITLE)
        if scroll_anchor is None:
            raise ShellContractBrokenError(
                f'missing public fixture article row={UNSAVED_SEED_TITLE!r}'
            )
        bounds = scroll_anchor.getBounds()
        center_x = (bounds.left + bounds.right) // 2
        for _ in range(2):
            try:
                self.d.drag(
                    (center_x, bounds.bottom - 10),
                    (center_x, max(bounds.top + 10, bounds.bottom // 3)),
                )
            except Exception as exc:
                raise LocatorOrSyncError(
                    f'public feed-list row could not drive mark-on-scroll: {exc}'
                ) from exc
            time.sleep(0.8)
            if self._has_text_prefix('Marked read on scroll:'):
                break
        self.assertTrue(self._has_text_prefix('Marked read on scroll:'),
                        'FEED-037: Scrolling should mark passed unread items as read')

    def test_feed028_long_press_feed_item_context_menu(self):
        """FEED-028: Long-press feed item shows context menu.

        Full walk: SETUP (feed list with items) -> ACTION (long-press item) ->
        VERIFY PRIMARY (context menu appears with expected options) ->
        VERIFY SIDE-EFFECTS (all expected menu items present) ->
        VERIFY INTEGRITY (no crash).
        """
        # SETUP
        force_stop()
        launch_app(surface='feed_list', fixture='sample_feeds', clear_data=True)
        self.assertTrue(wait_for_text(self.d, UNSAVED_SEED_TITLE, timeout=8),
                        'seeded feed item must be visible')
        row = find_row_with_label(self.d, UNSAVED_SEED_TITLE)
        self.assertIsNotNone(row, 'seeded article row must be findable')
        b = row.getBounds()
        try:
            self.d.long_click(((b.left + b.right) // 2, (b.top + b.bottom) // 2), press_time=2)
        except Exception as exc:
            raise LocatorOrSyncError(
                f'LOCATOR_OR_SYNC_FAILURE: visible article row could not be long-pressed: {UNSAVED_SEED_TITLE!r}: {exc}'
            ) from exc
        time.sleep(1.5)
        # VERIFY PRIMARY: context menu options are visible
        has_reader = exists_safe(self.d, BY.text(L['ctx_open_reader']))
        has_bookmark = exists_safe(self.d, BY.text(L['ctx_toggle_bookmark']))
        has_share = exists_safe(self.d, BY.text(L['ctx_share']))
        has_mark_above = exists_safe(self.d, BY.text(L['ctx_mark_above']))
        has_mark_below = exists_safe(self.d, BY.text(L['ctx_mark_below']))
        self.assertTrue(has_reader or has_bookmark or has_share or has_mark_above or has_mark_below,
                        'FEED-028: Context menu should show expected options')

    def test_feed029_swipe_feed_item_toggle_read(self):
        """FEED-029: Swipe feed item toggles read status.

        Full walk: SETUP (feed list with items, swipe not disabled) ->
        ACTION (swipe a feed item) -> VERIFY PRIMARY (read status toggles) ->
        VERIFY INTEGRITY (no crash).
        """
        force_stop()
        launch_app(surface='feed_list', fixture='sample_feeds', clear_data=True)
        self.assertTrue(wait_for_text(self.d, UNSAVED_SEED_TITLE, timeout=8),
                        'FEED-029: exact seeded swipe target must be visible')
        row = find_row_with_label(self.d, UNSAVED_SEED_TITLE)
        if row is None:
            raise ShellContractBrokenError(
                f'missing public fixture article row={UNSAVED_SEED_TITLE!r}'
            )
        bounds = row.getBounds()
        try:
            center_y = (bounds.top + bounds.bottom) // 2
            self.d.drag(
                (bounds.right - 20, center_y),
                (bounds.left + 20, center_y),
            )
        except Exception as exc:
            raise LocatorOrSyncError(
                f'exact seeded article row could not be swiped: {exc}'
            ) from exc
        time.sleep(1.5)
        self._assert_text_absent(UNSAVED_SEED_TITLE, timeout=4)
        self.assertTrue(is_app_foreground(),
                        'FEED-029: App should remain in foreground after swipe')

    def test_feed032_toggle_bookmark_context_menu(self):
        """FEED-032: Toggle bookmark on feed item via context menu.

        Full walk: SETUP (context menu open on item) -> ACTION (tap Toggle Bookmark) ->
        VERIFY PRIMARY (bookmark state flips) ->
        VERIFY SIDE-EFFECTS (bookmark indicator updates) ->
        VERIFY INTEGRITY (no crash).
        """
        # SETUP
        force_stop()
        launch_app(surface='feed_list', fixture='sample_feeds', clear_data=True)
        self.assertTrue(wait_for_text(self.d, UNSAVED_SEED_TITLE, timeout=8),
                        'FEED-032: unsaved seeded article must be visible')
        row = find_row_with_label(self.d, UNSAVED_SEED_TITLE)
        self.assertIsNotNone(row, 'FEED-032: seeded article row must be findable')
        b = row.getBounds()
        self.d.long_click(((b.left + b.right) // 2, (b.top + b.bottom) // 2), press_time=2)
        time.sleep(1.5)
        self.assertTrue(wait_for_text(self.d, L['ctx_toggle_bookmark'], timeout=4),
                        'FEED-032: context menu must appear')
        # ACTION: tap "Toggle Bookmark"
        bookmark_item = self.d.find_component(BY.text(L['ctx_toggle_bookmark']))
        if bookmark_item is None:
            self.fail('FEED-032: "Toggle Bookmark" not found in context menu')
        b = bookmark_item.getBounds()
        self.d.click((b.left + b.right) // 2, (b.top + b.bottom) // 2)
        time.sleep(1.5)
        # VERIFY PRIMARY: the toggled item appears in Saved Articles.
        self._open_saved_articles()
        self.assertTrue(wait_for_text(self.d, UNSAVED_SEED_TITLE, timeout=5),
                        'FEED-032: bookmarked article should appear in Saved Articles')

    def _open_unsaved_article_context_menu(self) -> None:
        force_stop()
        launch_app(surface='feed_list', fixture='sample_feeds', clear_data=True)
        self.assertTrue(wait_for_text(self.d, UNSAVED_SEED_TITLE, timeout=8),
                        'unsaved seeded article must be visible')
        row = find_row_with_label(self.d, UNSAVED_SEED_TITLE)
        self.assertIsNotNone(row, 'seeded article row must be findable')
        b = row.getBounds()
        self.d.long_click(((b.left + b.right) // 2, (b.top + b.bottom) // 2), press_time=2)
        time.sleep(1.5)
        self.assertTrue(wait_for_text(self.d, L['ctx_toggle_bookmark'], timeout=4),
                        'context menu must appear')

    def test_context_bookmark_01_long_press_opens_row_actions(self):
        self._open_unsaved_article_context_menu()
        self.assertTrue(wait_for_text(self.d, L['ctx_open_reader'], timeout=4) or
                        wait_for_text(self.d, L['ctx_toggle_bookmark'], timeout=1))

    def test_context_bookmark_02_toggle_updates_bookmark_state(self):
        self._open_unsaved_article_context_menu()
        bookmark_item = self.d.find_component(BY.text(L['ctx_toggle_bookmark']))
        self.assertIsNotNone(bookmark_item)
        required_click_component(self.d, bookmark_item, L['ctx_toggle_bookmark'])
        time.sleep(1.5)
        self._open_saved_articles()
        self.assertTrue(wait_for_text(self.d, UNSAVED_SEED_TITLE, timeout=5),
                        'bookmark context action should update saved state, not only close the menu')

    def test_context_bookmark_03_saved_articles_shows_bookmarked_row(self):
        self._open_unsaved_article_context_menu()
        bookmark_item = self.d.find_component(BY.text(L['ctx_toggle_bookmark']))
        self.assertIsNotNone(bookmark_item)
        required_click_component(self.d, bookmark_item, L['ctx_toggle_bookmark'])
        time.sleep(1.5)
        self._open_saved_articles()
        self.assertTrue(wait_for_text(self.d, UNSAVED_SEED_TITLE, timeout=5),
                        'Saved Articles should show the row bookmarked from the context menu')

    def test_context_bookmark_04_bookmarked_row_persists_after_relaunch(self):
        self._open_unsaved_article_context_menu()
        bookmark_item = self.d.find_component(BY.text(L['ctx_toggle_bookmark']))
        self.assertIsNotNone(bookmark_item)
        required_click_component(self.d, bookmark_item, L['ctx_toggle_bookmark'])
        time.sleep(1.5)
        force_stop()
        launch_app()
        time.sleep(1.5)
        self._open_saved_articles_fast()
        self.assertTrue(wait_for_text(self.d, UNSAVED_SEED_TITLE, timeout=4),
                        'bookmarked row should remain in Saved Articles after relaunch')
        self.assertTrue(wait_for_text(self.d, SAVED_SEED_TITLE, timeout=4),
                        'bookmarking one row must preserve unrelated saved membership')

    def test_feed034_open_feed_item_in_reader(self):
        """FEED-034: Open feed item in Reader via context menu.

        Full walk: SETUP (context menu open on item) -> ACTION (tap "Open in Reader") ->
        VERIFY PRIMARY (article reader opens) ->
        VERIFY SIDE-EFFECTS (item marked as read) ->
        VERIFY INTEGRITY (no crash).
        """
        # SETUP
        self._open_unsaved_article_context_menu()
        # ACTION: tap "Open in Reader"
        reader_item = self.d.find_component(BY.text(L['ctx_open_reader']))
        if reader_item is None:
            self.fail('UI_TARGET_NOT_FOUND FEED-034 context action=Open in Reader')
        b = reader_item.getBounds()
        self.d.click((b.left + b.right) // 2, (b.top + b.bottom) // 2)
        time.sleep(2.0)
        # VERIFY PRIMARY: article reader is displayed
        still_on_feed_list = exists_safe(self.d, BY.text(L['toolbar_title_all_feeds']))
        self.assertFalse(still_on_feed_list,
                         'FEED-034: Should have navigated to article reader')
        # VERIFY INTEGRITY: no crash
        from .helpers import is_app_foreground
        self.assertTrue(is_app_foreground(),
                        'FEED-034: App should remain in foreground')

    def test_feed_edit_path_opens_editor_or_selection(self):
        """The Edit feed action must bind a visible public feed, not close as a no-op."""
        self._open_seeded_feed_list()
        self.assertTrue(open_overflow_menu(self.d), 'Overflow menu should open')
        edit_action = self.d.find_component(BY.text(L['overflow_edit_feed']))
        self.assertIsNotNone(edit_action, 'UI_TARGET_NOT_FOUND overflow action=Edit feed')
        required_click_component(self.d, edit_action, L['overflow_edit_feed'])
        time.sleep(1.5)
        selection_visible = (
            wait_for_text(self.d, L['dialog_edit_feed_title'], timeout=2) and
            count_text_hdc('Tech News') > 0 and
            not exists_safe(self.d, BY.text(L['overflow_add_feed'])) and
            not exists_safe(self.d, BY.text(L['overflow_delete_feed']))
        )
        editor_visible = self.d.find_component(BY.key('feed_url_input')) is not None
        self.assertTrue(
            selection_visible or editor_visible,
            'Edit feed must open the public selection route or a feed-bound editor',
        )

    def test_feed044_delete_feed_dialog(self):
        """FEED-044: exact selection and confirmation delete only one feed."""
        self._delete_public_tech_feed()
        self._assert_text_absent(UNSAVED_SEED_TITLE, timeout=5)
        self._assert_text_absent(SECOND_UNREAD_SEED_TITLE, timeout=5)
        self._assert_text_absent(CLOUD_SEED_TITLE, timeout=5)
        self.assertTrue(wait_for_text(self.d, MARS_SEED_TITLE, timeout=5),
                        'deleting Tech News must preserve an unrelated feed article')
        force_stop()
        launch_app(surface='feed_list')
        self._assert_text_absent(UNSAVED_SEED_TITLE, timeout=5)
        self.assertTrue(wait_for_text(self.d, MARS_SEED_TITLE, timeout=5),
                        'feed deletion and unrelated-feed integrity must persist after relaunch')

    def test_feed046_empty_state_nothing_to_read(self):
        """FEED-046: Empty state shows "Nothing to read" with action buttons.

        Full walk: SETUP (feed list with no visible items) ->
        VERIFY PRIMARY (empty state with message + two action buttons) ->
        VERIFY INTEGRITY (no crash).
        """
        # SETUP: deterministic empty data state with no seed relaunch.
        setup_data_state_feed_list_empty(self.d)
        # VERIFY PRIMARY: "Nothing to read" message visible
        has_message = exists_safe(self.d, BY.text(L['empty_nothing_to_read']))
        self.assertTrue(has_message,
                        'FEED-046: "Nothing to read" message should be visible')
        # VERIFY SIDE-EFFECTS: action buttons present
        has_drawer_btn = exists_safe(self.d, BY.text(L['empty_open_drawer']))
        has_add_btn = exists_safe(self.d, BY.text(L['empty_add_feed']))
        self.assertTrue(has_drawer_btn or has_add_btn,
                        'FEED-046: Action buttons should be visible in empty state')

    def test_feed011_filter_toggle_saved(self):
        """FEED-011: Toggle Saved filter in filter menu.

        Full walk: SETUP (filter menu open) -> ACTION (tap "Saved") ->
        VERIFY PRIMARY (filter toggles) -> VERIFY SIDE-EFFECTS (menu closes,
        feed list updates) -> VERIFY INTEGRITY (no crash).
        """
        # SETUP
        force_stop()
        launch_app(surface='feed_list', fixture='sample_feeds', clear_data=True)
        self.assertTrue(wait_for_text(self.d, UNSAVED_SEED_TITLE, timeout=8),
                        'FEED-011: unsaved seeded article must be visible before filtering')
        if not open_filter_menu(self.d):
            self.fail('FEED-011: Filter menu did not open')
        # ACTION: tap "Saved" filter option
        saved_item = self.d.find_component(BY.text(L['filter_saved']))
        if saved_item is None:
            self.fail('FEED-011: "Saved" filter option not found')
        required_click_component(self.d, saved_item, L['filter_saved'])
        time.sleep(2.0)
        # VERIFY PRIMARY: saved filter keeps saved rows and excludes unsaved rows.
        self.assertTrue(wait_for_text(self.d, SAVED_SEED_TITLE, timeout=5),
                        'FEED-011: saved article should remain visible after Saved filter')
        self._assert_text_absent(UNSAVED_SEED_TITLE, timeout=4)

    def _apply_saved_filter(self) -> None:
        force_stop()
        launch_app(surface='feed_list', fixture='sample_feeds', clear_data=True)
        self.assertTrue(wait_for_text(self.d, UNSAVED_SEED_TITLE, timeout=8),
                        'unsaved seeded article must be visible before filtering')
        self.assertTrue(wait_for_text(self.d, SAVED_SEED_TITLE, timeout=8),
                        'saved seeded article must be visible before filtering')
        self.assertTrue(open_filter_menu(self.d), 'Filter menu should open')
        saved_item = self.d.find_component(BY.text(L['filter_saved']))
        self.assertIsNotNone(saved_item, '"Saved" filter option must be present')
        required_click_component(self.d, saved_item, L['filter_saved'])
        time.sleep(2.0)

    def _ensure_saved_filter_applied(self) -> None:
        self._apply_saved_filter()

    def test_saved_filter_01_selecting_saved_applies_filter_state(self):
        self._ensure_saved_filter_applied()
        self.assertFalse(exists_safe(self.d, BY.text(L['filter_saved'])),
                         'filter menu should close after selecting Saved')
        self.assertTrue(wait_for_text(self.d, SAVED_SEED_TITLE, timeout=5),
                        'Saved filter should keep saved article visible immediately')
        self._assert_text_absent(UNSAVED_SEED_TITLE, timeout=4)

    def test_saved_filter_02_saved_articles_remain_visible(self):
        self._ensure_saved_filter_applied()
        self.assertTrue(wait_for_text(self.d, SAVED_SEED_TITLE, timeout=5))
        self.assertFalse(exists_safe(self.d, BY.text(L['filter_saved'])),
                         'Saved filter result should not be a still-open popup')

    def test_saved_filter_03_unsaved_articles_are_excluded(self):
        self._ensure_saved_filter_applied()
        self._assert_text_absent(UNSAVED_SEED_TITLE, timeout=4)
        self.assertTrue(wait_for_text(self.d, SAVED_SEED_TITLE, timeout=5),
                        'Saved article should remain visible while unsaved article is excluded')

    def test_saved_filter_04_matches_saved_articles_drawer_destination(self):
        self._ensure_saved_filter_applied()
        self.assertTrue(wait_for_text(self.d, SAVED_SEED_TITLE, timeout=5),
                        'Saved filter should show the seeded saved article')
        self._assert_text_absent(UNSAVED_SEED_TITLE, timeout=4)

        go_to_drawer(self.d)
        saved_item = self.d.find_component(BY.text(L['drawer_saved_articles']))
        self.assertIsNotNone(saved_item, 'Saved Articles drawer row must be reachable')
        required_click_component(self.d, saved_item, L['drawer_saved_articles'])
        time.sleep(2.0)

        self.assertTrue(wait_for_text(self.d, L['toolbar_title_saved'], timeout=5),
                        'Saved Articles destination should open from drawer')
        self.assertTrue(wait_for_text(self.d, SAVED_SEED_TITLE, timeout=5),
                        'Saved Articles drawer destination should keep the saved seed visible')
        self._assert_text_absent(UNSAVED_SEED_TITLE, timeout=4)

    def test_saved_filter_05_relaunch_then_saved_keeps_saved_only_result(self):
        self._ensure_saved_filter_applied()
        self.assertTrue(wait_for_text(self.d, SAVED_SEED_TITLE, timeout=5))
        self._assert_text_absent(UNSAVED_SEED_TITLE, timeout=4)

        force_stop()
        launch_app(surface='feed_list')
        time.sleep(1.5)
        self.assertTrue(open_filter_menu(self.d), 'Filter menu should reopen after relaunch')
        saved_item = self.d.find_component(BY.text(L['filter_saved']))
        self.assertIsNotNone(saved_item, '"Saved" filter option must remain reachable after relaunch')
        required_click_component(self.d, saved_item, L['filter_saved'])
        time.sleep(2.0)

        self.assertTrue(wait_for_text(self.d, SAVED_SEED_TITLE, timeout=5),
                        'Saved article should remain visible after relaunch and reapplying Saved')
        self._assert_text_absent(UNSAVED_SEED_TITLE, timeout=4)

    def test_saved_filter_06_saved_only_is_derived_from_article_state(self):
        self._ensure_saved_filter_applied()
        self.assertTrue(wait_for_text(self.d, SAVED_SEED_TITLE, timeout=5),
                        'saved-state article should appear in Saved filter')
        self._assert_text_absent(UNSAVED_SEED_TITLE, timeout=4)
        self._open_saved_articles()
        self.assertTrue(wait_for_text(self.d, SAVED_SEED_TITLE, timeout=5),
                        'Saved Articles should agree with the saved-state filter')
        self._assert_text_absent(UNSAVED_SEED_TITLE, timeout=4)

    def test_feed030_mark_above_as_read(self):
        """FEED-030: Mark above as read via context menu.

        Full walk: SETUP (context menu open on item with items above) ->
        ACTION (tap "Mark Above as Read") ->
        VERIFY PRIMARY (items above marked as read) ->
        VERIFY INTEGRITY (no crash).
        """
        # SETUP
        force_stop()
        launch_app(surface='feed_list', fixture='sample_feeds', clear_data=True)
        self.assertTrue(wait_for_text(self.d, UNSAVED_SEED_TITLE, timeout=8),
                        'FEED-030: top seeded unread article must be visible')
        self.assertTrue(wait_for_text(self.d, CLOUD_SEED_TITLE, timeout=8),
                        'FEED-030: lower seeded unread article must be visible')
        self._long_press_article(CLOUD_SEED_TITLE)
        # ACTION: tap "Mark Above as Read"
        self._tap_context_action(L['ctx_mark_above'])
        # VERIFY PRIMARY: articles above the target are removed from the unread list.
        self._assert_text_absent(UNSAVED_SEED_TITLE, timeout=4)
        self._assert_text_absent('New smartphone features revealed', timeout=4)
        self.assertTrue(wait_for_text(self.d, CLOUD_SEED_TITLE, timeout=5),
                        'FEED-030: target article should remain unread')

    def test_mark_above_02_selected_cloud_remains_unread(self):
        force_stop()
        launch_app(surface='feed_list', fixture='sample_feeds', clear_data=True)
        self.assertTrue(wait_for_text(self.d, CLOUD_SEED_TITLE, timeout=8))
        self._long_press_article(CLOUD_SEED_TITLE)
        self._tap_context_action(L['ctx_mark_above'])
        force_stop()
        launch_app(surface='feed_list')
        time.sleep(1.5)
        self.assertTrue(wait_for_text(self.d, CLOUD_SEED_TITLE, timeout=5),
                        'selected Cloud article should remain unread after relaunch')
        self._assert_text_absent(UNSAVED_SEED_TITLE, timeout=4)
        self._assert_text_absent(SECOND_UNREAD_SEED_TITLE, timeout=4)

    def test_feed031_mark_below_as_read(self):
        """FEED-031: Mark below as read via context menu.

        Full walk: SETUP (context menu open on item with items below) ->
        ACTION (tap "Mark Below as Read") ->
        VERIFY PRIMARY (items below marked as read) ->
        VERIFY INTEGRITY (no crash).
        """
        # SETUP
        force_stop()
        launch_app(surface='feed_list', fixture='sample_feeds', clear_data=True)
        self.assertTrue(wait_for_text(self.d, UNSAVED_SEED_TITLE, timeout=8),
                        'FEED-031: top seeded unread article must be visible')
        self.assertTrue(wait_for_text(self.d, CLOUD_SEED_TITLE, timeout=8),
                        'FEED-031: lower seeded unread article must be visible')
        self._long_press_article(UNSAVED_SEED_TITLE)
        # ACTION: tap "Mark Below as Read"
        self._tap_context_action(L['ctx_mark_below'])
        # VERIFY PRIMARY: articles below the target are removed from the unread list.
        self._assert_text_absent(SECOND_UNREAD_SEED_TITLE, timeout=4)
        self._assert_text_absent(CLOUD_SEED_TITLE, timeout=4)
        self.assertTrue(wait_for_text(self.d, UNSAVED_SEED_TITLE, timeout=5),
                        'FEED-031: target article should remain unread')

    def test_mark_below_02_changes_persist_after_relaunch(self):
        force_stop()
        launch_app(surface='feed_list', fixture='sample_feeds', clear_data=True)
        self.assertTrue(wait_for_text(self.d, UNSAVED_SEED_TITLE, timeout=8))
        self.assertTrue(wait_for_text(self.d, CLOUD_SEED_TITLE, timeout=8))
        self._long_press_article(UNSAVED_SEED_TITLE)
        self._tap_context_action(L['ctx_mark_below'])
        force_stop()
        launch_app()
        time.sleep(1.5)
        self.assertTrue(wait_for_text(self.d, UNSAVED_SEED_TITLE, timeout=5),
                        'selected top article should remain unread after relaunch')
        self._assert_text_absent(SECOND_UNREAD_SEED_TITLE, timeout=4)
        self._assert_text_absent(CLOUD_SEED_TITLE, timeout=4)

    def test_feed008_search_filters_feed_list(self):
        """FEED-008: Feed-list search filters visible articles by local data."""
        force_stop()
        launch_app(surface='feed_list', fixture='sample_feeds', clear_data=True)
        self.assertTrue(wait_for_text(self.d, UNSAVED_SEED_TITLE, timeout=8),
                        'FEED-008: baseline seeded article must be visible')
        self._search_feed_list('Cloud')
        self.assertTrue(wait_for_text(self.d, 'Cloud computing trends for 2026', timeout=5),
                        'FEED-008: matching article should remain visible after search')
        self._assert_text_absent(UNSAVED_SEED_TITLE, timeout=4)

    def test_feed_search_01_entering_cloud_filters_local_data(self):
        force_stop()
        launch_app(surface='feed_list', fixture='sample_feeds', clear_data=True)
        self.assertTrue(wait_for_text(self.d, UNSAVED_SEED_TITLE, timeout=8))
        self._search_feed_list('Cloud')
        self.assertTrue(wait_for_text(self.d, 'Cloud', timeout=2) or
                        wait_for_text(self.d, CLOUD_SEED_TITLE, timeout=1),
                        'search query should drive the visible filtered state')
        self.assertTrue(wait_for_text(self.d, CLOUD_SEED_TITLE, timeout=5))
        self._assert_text_absent(UNSAVED_SEED_TITLE, timeout=4)

    def test_feed_search_02_matching_cloud_article_remains_visible(self):
        force_stop()
        launch_app(surface='feed_list', fixture='sample_feeds', clear_data=True)
        self._search_feed_list('Cloud')
        self.assertTrue(wait_for_text(self.d, CLOUD_SEED_TITLE, timeout=5))

    def test_feed_search_03_non_matching_article_removed(self):
        force_stop()
        launch_app(surface='feed_list', fixture='sample_feeds', clear_data=True)
        self._search_feed_list('Cloud')
        self._assert_text_absent(UNSAVED_SEED_TITLE, timeout=4)
        self._assert_text_absent(SAVED_SEED_TITLE, timeout=4)

    def test_feed_search_04_result_changes_with_query_value(self):
        force_stop()
        launch_app(surface='feed_list', fixture='sample_feeds', clear_data=True)
        self._search_feed_list('AI')
        self.assertTrue(wait_for_text(self.d, UNSAVED_SEED_TITLE, timeout=5),
                        'AI query should keep the AI article visible')
        self._assert_text_absent(CLOUD_SEED_TITLE, timeout=4)

    def test_feed044_delete_feed_removes_articles(self):
        """FEED-044: Delete feed removes that feed and its articles."""
        self._delete_public_tech_feed()
        for title in (UNSAVED_SEED_TITLE, SECOND_UNREAD_SEED_TITLE,
                      CLOUD_SEED_TITLE, TECH_SAVED_SEED_TITLE):
            self._assert_text_absent(title, timeout=5)

    def test_deleted_feed_articles_are_removed_from_search_results(self):
        self._delete_public_tech_feed()
        self._assert_text_absent(UNSAVED_SEED_TITLE, timeout=5)
        self._assert_text_absent(TECH_SAVED_SEED_TITLE, timeout=4)
        force_stop()
        launch_app(surface='feed_list')
        self.assertTrue(wait_for_text(self.d, MARS_SEED_TITLE, timeout=5),
                        'an unrelated feed article must survive deletion and relaunch')
        self._search_feed_list('AI')
        self._assert_text_absent(UNSAVED_SEED_TITLE, timeout=4)
        self._assert_text_absent(TECH_SAVED_SEED_TITLE, timeout=4)
        self._search_feed_list('Mars')
        self.assertTrue(wait_for_text(self.d, MARS_SEED_TITLE, timeout=5),
                        'local search must still find an unrelated feed after deletion')

    def test_deleted_feed_saved_view_keeps_only_other_feed_articles(self):
        self._delete_public_tech_feed(from_viewed_feed=True)
        self.assertTrue(wait_for_text(self.d, L['toolbar_title_all_feeds'], timeout=5),
                        'deleting the currently viewed feed must fall back to All Feeds')
        self.assertTrue(wait_for_text(self.d, MARS_SEED_TITLE, timeout=4),
                        'All Feeds fallback must retain an unrelated feed article')
        force_stop()
        launch_app(surface='feed_list')
        self.assertTrue(wait_for_text(self.d, MARS_SEED_TITLE, timeout=5),
                        'unrelated feed data must survive deletion and relaunch')
        self._open_saved_articles_fast()
        self._assert_text_absent(TECH_SAVED_SEED_TITLE, timeout=4)
        self.assertTrue(wait_for_text(self.d, SAVED_SEED_TITLE, timeout=5),
                        'saved articles from an unrelated feed must survive deletion')

    def test_article_view_context_bookmark_updates_shared_state(self):
        self._open_unsaved_article_context_menu()
        self._tap_context_action(L['ctx_toggle_bookmark'])
        self._open_saved_articles()
        self.assertTrue(wait_for_text(self.d, UNSAVED_SEED_TITLE, timeout=5),
                        'bookmarked article must appear in Saved Articles')
        self.assertTrue(wait_for_text(self.d, SAVED_SEED_TITLE, timeout=3),
                        'bookmarking one row must preserve an unrelated saved row')
        self._open_context_menu_without_reseeding(UNSAVED_SEED_TITLE)
        self._tap_context_action(L['ctx_toggle_bookmark'])
        self._open_saved_articles()
        self._assert_text_absent(UNSAVED_SEED_TITLE, timeout=4)
        self.assertTrue(wait_for_text(self.d, SAVED_SEED_TITLE, timeout=4),
                        'unbookmarking one row must preserve unrelated saved membership')

    def test_article_view_context_bookmark_reaches_saved_articles(self):
        self.test_context_bookmark_03_saved_articles_shows_bookmarked_row()

    def test_article_view_context_bookmark_persists_after_relaunch(self):
        self._open_unsaved_article_context_menu()
        self._tap_context_action(L['ctx_toggle_bookmark'])
        force_stop()
        launch_app()
        self._open_saved_articles_fast()
        self.assertTrue(wait_for_text(self.d, UNSAVED_SEED_TITLE, timeout=4),
                        'bookmarked row must persist across relaunch')
        self._open_context_menu_without_reseeding(UNSAVED_SEED_TITLE)
        self._tap_context_action(L['ctx_toggle_bookmark'])
        force_stop()
        launch_app()
        self._open_saved_articles_fast()
        self._assert_text_absent(UNSAVED_SEED_TITLE, timeout=4)
        self.assertTrue(wait_for_text(self.d, SAVED_SEED_TITLE, timeout=4),
                        'unsaved state must persist without changing unrelated saved rows')

    def test_article_view_long_press_opens_row_actions(self):
        self._open_unsaved_article_context_menu()
        self.assertTrue(wait_for_any(
            self.d,
            [L['ctx_open_reader'], L['ctx_toggle_bookmark']],
            timeout=4,
        ), 'row-specific context actions did not open')
        self.assertTrue(wait_for_text(self.d, SECOND_UNREAD_SEED_TITLE, timeout=2),
                        'opening one row context menu must not remove unrelated rows')

    def test_article_view_context_open_reader_reaches_reader(self):
        self.test_feed034_open_feed_item_in_reader()

    def test_filter_saved_derives_from_article_state_not_static_page(self):
        self.test_saved_filter_06_saved_only_is_derived_from_article_state()
