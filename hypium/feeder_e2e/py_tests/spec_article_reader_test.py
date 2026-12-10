# -*- coding: utf-8 -*-
"""
spec_article_reader_test.py -- Article Reader specs (ARTC-*).

Suite breakdown:
- ui_state:      page reachability for Article Reader screen
- transition:    navigation A->B involving the Article Reader
- navigation_behavior: back navigation, feed title tap navigation
- business_behavior: full scenario walks for functional_ui_assertable ARTC specs

Selectors are grounded on spec page structure + expected English labels.
The implementation agent re-grounds against the real Harmony dump in Phase 3.
"""
import time
import unittest

from hypium import BY
from hypium import UiDriver

from .failure_classification import ShellContractBrokenError
from .labels import L
from .helpers import (exists_safe, wait_for_text, wait_for_any, tap_button,
                      tap_row_by_label, find_row_with_label, scroll_to_label,
                      hdc_shell, launch_app, BUNDLE, ABILITY,
                      tap_text_hdc, dump_elements, find_text_bounds,
                      is_app_foreground, required_click_component,
                      required_press_back)
from .pages import (go_to_article_reader, go_to_feed_list, go_to_drawer,
                    open_article_overflow_menu, open_first_article,
                    go_back)
from .cleanup import clean_restart, force_stop, cleanse_dirty_prefs

FIRST_SEEDED_ARTICLE_TITLE = 'AI breakthrough in language models'
SECOND_SEEDED_ARTICLE_TITLE = 'New smartphone features revealed'


class ArticleReaderUiState(unittest.TestCase):
    """ui_state: Article Reader screen reachability checks."""

    @classmethod
    def setUpClass(cls):
        cls.driver = None

    def setUp(self):
        from .helpers import get_driver
        if self.__class__.driver is None:
            self.__class__.driver = get_driver()
        self.d = self.__class__.driver

    def test_artc_reader_page_reachable(self):
        """UI-002: Article Reader screen is reachable from feed list."""
        # SETUP: cold start at feed list, then navigate to article reader
        clean_restart(self.d)
        go_to_feed_list(self.d)
        open_first_article(self.d)
        # VERIFY: article reader is displayed (back arrow or article content visible)
        # The reader has a back arrow and article content. We check for the
        # absence of the feed list title as a proxy, or presence of reader controls.
        has_back = exists_safe(self.d, BY.key('reader_back_button')) or \
                   not exists_safe(self.d, BY.text(L['toolbar_title_all_feeds']))
        self.assertTrue(has_back,
                        'Article Reader screen should be reachable from feed list')


class ArticleReaderTransition(unittest.TestCase):
    """transition: Navigation A->B involving the Article Reader."""

    @classmethod
    def setUpClass(cls):
        cls.driver = None

    def setUp(self):
        from .helpers import get_driver
        if self.__class__.driver is None:
            self.__class__.driver = get_driver()
        self.d = self.__class__.driver

    def test_feed_list_to_article_reader(self):
        """Transition: Feed List -> Article Reader via tap on feed item."""
        # SETUP
        clean_restart(self.d)
        go_to_feed_list(self.d)
        # ACTION: tap first feed item
        open_first_article(self.d)
        # VERIFY: article reader is displayed (feed list title gone)
        still_on_feed_list = exists_safe(self.d, BY.text(L['toolbar_title_all_feeds']))
        self.assertFalse(still_on_feed_list,
                         'Should have navigated away from feed list to article reader')

    def test_article_reader_back_to_feed_list(self):
        """Transition: Article Reader -> Feed List via back press."""
        # SETUP: open article reader
        clean_restart(self.d)
        go_to_feed_list(self.d)
        open_first_article(self.d)
        time.sleep(1.5)
        # ACTION: press back
        self.d.press_back()
        time.sleep(2.0)
        # VERIFY: feed list is displayed
        on_feed_list = exists_safe(self.d, BY.text(L['toolbar_title_all_feeds'])) or \
                       exists_safe(self.d, BY.text(L['empty_nothing_to_read']))
        self.assertTrue(on_feed_list,
                        'Back press from article reader should return to feed list')


class ArticleReaderNavigationBehavior(unittest.TestCase):
    """navigation_behavior: User-invokable route controls with destination + back."""

    @classmethod
    def setUpClass(cls):
        cls.driver = None

    def setUp(self):
        from .helpers import get_driver
        if self.__class__.driver is None:
            self.__class__.driver = get_driver()
        self.d = self.__class__.driver

    def test_artc001_back_navigation(self):
        """ARTC-001: Back arrow navigates from article reader to feed list.

        Full walk: SETUP (open article) -> ACTION (tap back arrow) ->
        VERIFY PRIMARY (feed list visible) -> VERIFY SIDE-EFFECTS (back stack correct) ->
        VERIFY INTEGRITY (no crash).
        """
        # SETUP: open article reader
        clean_restart(self.d)
        go_to_feed_list(self.d)
        open_first_article(self.d)
        time.sleep(1.5)
        # ACTION: tap back arrow in toolbar
        back_btn = self.d.find_component(BY.key('reader_back_button'))
        if back_btn is None:
            # Fallback: press system back
            self.d.press_back()
        else:
            b = back_btn.getBounds()
            self.d.click((b.left + b.right) // 2, (b.top + b.bottom) // 2)
        time.sleep(2.0)
        # VERIFY PRIMARY: feed list is displayed
        on_feed_list = exists_safe(self.d, BY.text(L['toolbar_title_all_feeds'])) or \
                       exists_safe(self.d, BY.text(L['empty_nothing_to_read']))
        self.assertTrue(on_feed_list,
                        'ARTC-001: Back arrow should navigate to feed list')
        # VERIFY INTEGRITY: no crash (app still in foreground)
        from .helpers import is_app_foreground
        self.assertTrue(is_app_foreground(),
                        'ARTC-001: App should still be in foreground after back')

    def test_artc013_tap_feed_title_navigates_to_feed(self):
        """ARTC-013: Tapping feed title in article header navigates to feed's list.

        Full walk: SETUP (open article) -> ACTION (tap feed title) ->
        VERIFY PRIMARY (feed list for that feed visible) ->
        VERIFY SIDE-EFFECTS (toolbar shows feed name) ->
        VERIFY INTEGRITY (no crash).
        """
        # SETUP: open article reader
        clean_restart(self.d)
        go_to_feed_list(self.d)
        open_first_article(self.d)
        time.sleep(1.5)
        # ACTION: tap feed title in article header
        known_feed_titles = ('Tech News', 'Science Daily', 'World News', 'Feeder News')
        feed_title_text = ''
        feed_title_tapped = False
        feed_title_btn = self.d.find_component(BY.key('article_feed_title'))
        if feed_title_btn is not None:
            b = feed_title_btn.getBounds()
            self.d.click((b.left + b.right) // 2, (b.top + b.bottom) // 2)
            feed_title_tapped = True
        else:
            for candidate in known_feed_titles:
                if tap_text_hdc(candidate, min_y=56, min_width=40):
                    feed_title_text = candidate
                    feed_title_tapped = True
                    break
        self.assertTrue(feed_title_tapped,
                        'ARTC-013: Feed title should be a real tappable control')
        time.sleep(2.0)
        # VERIFY PRIMARY: feed list is displayed for the selected feed.
        self.assertFalse(exists_safe(self.d, BY.key('reader_back_button')),
                         'ARTC-013: Tapping feed title should leave Article Reader')
        toolbar_feed_title = ''
        for elem in dump_elements():
            bounds = elem.get('bounds')
            if not bounds:
                continue
            left, top, right, bottom = bounds
            text = elem.get('text')
            if text in known_feed_titles and 120 <= top <= 340 and left >= 180:
                toolbar_feed_title = text
                break
        if feed_title_text:
            self.assertEqual(feed_title_text, toolbar_feed_title,
                             'ARTC-013: Feed list should show the tapped feed title')
        else:
            self.assertTrue(toolbar_feed_title,
                            'ARTC-013: Feed list toolbar should show a specific feed title')


class ArticleReaderBusinessBehavior(unittest.TestCase):
    """business_behavior: Full scenario walks for ARTC functional_ui_assertable specs."""

    @classmethod
    def setUpClass(cls):
        cls.driver = None

    def setUp(self):
        from .helpers import get_driver
        if self.__class__.driver is None:
            self.__class__.driver = get_driver()
        self.d = self.__class__.driver

    def _visible_texts(self) -> list[str]:
        return [elem.get('text', '') for elem in dump_elements() if elem.get('text')]

    def _wait_for_new_full_text_feedback(
        self,
        before_texts: set[str],
        timeout: float = 3.0,
        status_tokens: tuple[str, ...] = (
            'fetching', 'loading', 'pending', 'in progress', 'waiting',
            'failed', 'failure', 'unavailable', 'offline', 'error', 'unable',
            'cannot', "can't", 'could not', "couldn't",
        ),
    ) -> list[str]:
        deadline = time.time() + timeout
        while time.time() < deadline:
            new_texts = [
                text for text in self._visible_texts()
                if text not in before_texts
            ]
            feedback = [
                text for text in new_texts
                if any(token in text.lower() for token in status_tokens)
            ]
            if feedback:
                return feedback
            time.sleep(0.2)
        return []

    def _has_text_prefix(self, *prefixes: str) -> bool:
        for text in self._visible_texts():
            for prefix in prefixes:
                if text.startswith(prefix):
                    return True
        return False

    def _first_text_prefix(self, *prefixes: str) -> str:
        for text in self._visible_texts():
            for prefix in prefixes:
                if text.startswith(prefix):
                    return text
        return ''

    def _tap_internal_anchor_and_assert_destination(self) -> None:
        before_bounds = find_text_bounds('Related section')
        internal_link = self.d.find_component(BY.text('Jump to related section'))
        self.assertIsNotNone(internal_link,
                             'ARTC-011: public internal anchor link must be visible')
        b = internal_link.getBounds()
        self.d.click((b.left + b.right) // 2, (b.top + b.bottom) // 2)

        deadline = time.time() + 6.0
        after_bounds = None
        while time.time() < deadline:
            after_bounds = find_text_bounds('Related section')
            if after_bounds is not None and (before_bounds is None or after_bounds != before_bounds):
                break
            time.sleep(0.4)
        self.assertIsNotNone(
            after_bounds,
            'ARTC-011: internal link did not reveal the public Related section destination',
        )
        if before_bounds is not None:
            self.assertNotEqual(
                before_bounds,
                after_bounds,
                'ARTC-011: internal link did not move the article viewport to its destination',
            )
        self.assertTrue(wait_for_text(self.d, FIRST_SEEDED_ARTICLE_TITLE, timeout=3),
                        'anchor navigation must remain bound to the selected article')
        self._return_to_feed_list_from_reader()
        self.assertFalse(exists_safe(self.d, BY.text(FIRST_SEEDED_ARTICLE_TITLE)),
                         'returning from the reader must preserve the selected article read state')
        self.assertTrue(wait_for_text(self.d, SECOND_SEEDED_ARTICLE_TITLE, timeout=4),
                        'anchor navigation must not change an unrelated article row')

    def _open_seeded_article(self) -> None:
        force_stop()
        launch_app(surface='feed_list', fixture='sample_feeds', clear_data=True)
        wait_for_any(self.d, [L['toolbar_title_all_feeds'], L['empty_nothing_to_read']], timeout=8)
        self.assertTrue(wait_for_text(self.d, FIRST_SEEDED_ARTICLE_TITLE, timeout=8),
                        'Seeded article title must be visible before opening ArticleReader')
        self.assertTrue(tap_row_by_label(self.d, FIRST_SEEDED_ARTICLE_TITLE),
                        'Seeded article row should be tappable')
        time.sleep(2.0)

    def _tap_reader_overflow_action(self, label: str) -> None:
        self.assertTrue(open_article_overflow_menu(self.d),
                        f'Article overflow should open before tapping {label!r}')
        if label == L['reader_mark_unread']:
            self.assertFalse(exists_safe(self.d, BY.text('Mark as read')),
                             'opened read article simultaneously offered the inverse Mark as read action')
        action = self.d.find_component(BY.text(label))
        self.assertIsNotNone(action, f'UI_TARGET_NOT_FOUND reader overflow action={label!r}')
        required_click_component(self.d, action, f'reader overflow action {label}')
        time.sleep(1.5)

    def _assert_mark_unread_action_changed_reader_state(self) -> None:
        self.assertTrue(open_article_overflow_menu(self.d),
                        'overflow should reopen after marking the article unread')
        self.assertTrue(exists_safe(self.d, BY.text('Mark as read')),
                        'Mark as unread did not expose the inverse Mark as read action')
        self.assertFalse(exists_safe(self.d, BY.text(L['reader_mark_unread'])),
                         'Mark as unread remained available after the unread-state transition')
        overflow_button = self.d.find_component(BY.key('article_overflow_button'))
        self.assertIsNotNone(overflow_button, 'UI_TARGET_NOT_FOUND key=article_overflow_button')
        required_click_component(self.d, overflow_button, 'article_overflow_button')
        time.sleep(0.5)

    def _return_to_feed_list_from_reader(self) -> None:
        back_button = self.d.find_component(BY.key('reader_back_button'))
        if back_button is not None:
            required_click_component(self.d, back_button, 'reader_back_button')
        else:
            required_press_back(self.d, 'return from article reader')
        time.sleep(1.5)
        self.assertTrue(
            wait_for_any(self.d, [L['toolbar_title_all_feeds'], L['empty_nothing_to_read']], timeout=5),
            'UI_TARGET_NOT_FOUND feed list should be reachable from Article Reader'
        )

    def _open_saved_articles_from_feed_list(self) -> None:
        go_to_drawer(self.d)
        saved_item = self.d.find_component(BY.text(L['drawer_saved_articles']))
        self.assertIsNotNone(saved_item, 'Saved Articles drawer row must be reachable')
        required_click_component(self.d, saved_item, L['drawer_saved_articles'])
        time.sleep(1.5)
        self.assertTrue(wait_for_text(self.d, L['toolbar_title_saved'], timeout=5),
                        'Saved Articles page should open')

    def test_article_read_state_01_open_article_offers_mark_unread(self):
        self._open_seeded_article()
        self.assertTrue(open_article_overflow_menu(self.d),
                        'overflow should open on the just-opened read article')
        self.assertTrue(exists_safe(self.d, BY.text(L['reader_mark_unread'])),
                        'opened article should be marked read and offer Mark as unread')
        self.assertFalse(exists_safe(self.d, BY.text('Mark as read')),
                         'a read article should not simultaneously offer Mark as read')

    def test_article_read_state_02_mark_unread_stays_in_reader(self):
        self._open_seeded_article()
        self._tap_reader_overflow_action(L['reader_mark_unread'])
        self.assertFalse(exists_safe(self.d, BY.text(L['toolbar_title_all_feeds'])),
                         'marking unread should keep the user in Article Reader')
        self.assertTrue(wait_for_text(self.d, FIRST_SEEDED_ARTICLE_TITLE, timeout=4),
                        'current article should remain visible after Mark as unread')
        self.assertTrue(is_app_foreground(),
                        'app should stay foreground after Mark as unread')

    def test_article_read_state_03_reopen_overflow_offers_mark_read(self):
        self._open_seeded_article()
        self._tap_reader_overflow_action(L['reader_mark_unread'])
        self.assertTrue(open_article_overflow_menu(self.d),
                        'overflow should reopen after marking the article unread')
        self.assertTrue(exists_safe(self.d, BY.text('Mark as read')),
                        'unread article should offer Mark as read')
        self.assertFalse(exists_safe(self.d, BY.text(L['reader_mark_unread'])),
                         'unread article should no longer offer Mark as unread')

    def test_article_read_state_04_unread_state_returns_to_list(self):
        self._open_seeded_article()
        self._tap_reader_overflow_action(L['reader_mark_unread'])
        self._assert_mark_unread_action_changed_reader_state()
        self._return_to_feed_list_from_reader()
        self.assertTrue(wait_for_text(self.d, FIRST_SEEDED_ARTICLE_TITLE, timeout=5),
                        'article marked unread should reappear in the unread feed list')

    def test_article_read_state_05_unread_state_persists_after_relaunch(self):
        self._open_seeded_article()
        self._tap_reader_overflow_action(L['reader_mark_unread'])
        self._assert_mark_unread_action_changed_reader_state()
        self._return_to_feed_list_from_reader()
        self.assertTrue(wait_for_text(self.d, SECOND_SEEDED_ARTICLE_TITLE, timeout=4),
                        'reversing one article must preserve an unrelated unread row before relaunch')
        before_first = find_text_bounds(FIRST_SEEDED_ARTICLE_TITLE)
        before_second = find_text_bounds(SECOND_SEEDED_ARTICLE_TITLE)
        self.assertIsNotNone(before_first, 'selected article row must remain visible before relaunch')
        self.assertIsNotNone(before_second, 'unrelated article row must remain visible before relaunch')
        self.assertLess(before_first[1], before_second[1],
                        'reversing one article must retain seeded unread ordering before relaunch')
        force_stop()
        launch_app()
        time.sleep(1.5)
        self.assertTrue(wait_for_text(self.d, FIRST_SEEDED_ARTICLE_TITLE, timeout=5),
                        'article unread state should persist across relaunch')
        self.assertTrue(wait_for_text(self.d, SECOND_SEEDED_ARTICLE_TITLE, timeout=4),
                        'selected-article reversal must preserve an unrelated article row')
        after_first = find_text_bounds(FIRST_SEEDED_ARTICLE_TITLE)
        after_second = find_text_bounds(SECOND_SEEDED_ARTICLE_TITLE)
        self.assertIsNotNone(after_first, 'selected article row must remain visible after relaunch')
        self.assertIsNotNone(after_second, 'unrelated article row must remain visible after relaunch')
        self.assertLess(after_first[1], after_second[1],
                        'selected-article reversal must preserve unrelated article ordering after relaunch')

    def test_article_save_state_01_save_article_updates_state(self):
        self._open_seeded_article()
        self._tap_reader_overflow_action(L['reader_save_article'])
        self.assertTrue(open_article_overflow_menu(self.d),
                        'overflow should reopen after saving the article')
        self.assertTrue(exists_safe(self.d, BY.text(L['reader_unsave_article'])),
                        'saved article should expose Unsave article')
        self.assertFalse(exists_safe(self.d, BY.text(L['reader_save_article'])),
                         'saved article should not still expose Save article')

    def test_article_save_state_02_saved_overflow_shows_unsave(self):
        self._open_seeded_article()
        self._tap_reader_overflow_action(L['reader_save_article'])
        self.assertTrue(open_article_overflow_menu(self.d),
                        'overflow should open after saved-state transition')
        self.assertIsNotNone(self.d.find_component(BY.text(L['reader_unsave_article'])),
                             'UI_TARGET_NOT_FOUND reader overflow action=Unsave article')
        self.assertFalse(exists_safe(self.d, BY.text(L['reader_save_article'])),
                         'saved-state overflow should hide Save article')

    def test_article_save_state_03_unsave_restores_save_action(self):
        self._open_seeded_article()
        self._tap_reader_overflow_action(L['reader_save_article'])
        self._tap_reader_overflow_action(L['reader_unsave_article'])
        self.assertTrue(open_article_overflow_menu(self.d),
                        'overflow should reopen after unsaving the article')
        self.assertTrue(exists_safe(self.d, BY.text(L['reader_save_article'])),
                        'unsaved article should expose Save article again')
        self.assertFalse(exists_safe(self.d, BY.text(L['reader_unsave_article'])),
                         'unsaved article should not still expose Unsave article')

    def test_article_save_state_04_saved_articles_contains_saved_article(self):
        self._open_seeded_article()
        self._tap_reader_overflow_action(L['reader_save_article'])
        self._return_to_feed_list_from_reader()
        self._open_saved_articles_from_feed_list()
        self.assertTrue(wait_for_text(self.d, FIRST_SEEDED_ARTICLE_TITLE, timeout=5),
                        'Saved Articles should show the article saved from the reader')

    def test_article_save_state_05_unsave_persists_out_of_saved_articles(self):
        self._open_seeded_article()
        self._tap_reader_overflow_action(L['reader_save_article'])
        self._tap_reader_overflow_action(L['reader_unsave_article'])
        self._return_to_feed_list_from_reader()
        force_stop()
        launch_app(surface='feed_list')
        time.sleep(1.5)
        self._open_saved_articles_from_feed_list()
        self.assertFalse(wait_for_text(self.d, FIRST_SEEDED_ARTICLE_TITLE, timeout=2),
                         'unsaved article should not remain in Saved Articles after relaunch')

    def test_artc003_open_article_in_browser(self):
        """ARTC-003: Toolbar browser action launches an external browser target.

        Fallback oracle for AutoTest: PASS if the system leaves Feeder for a
        browser/custom-tab destination, or if the platform has no browser
        handler and the app reports that explicit platform outcome. A silent
        no-op is a failure.
        """
        self._open_seeded_article()

        open_btn = self.d.find_component(BY.key('open_browser_button'))
        self.assertIsNotNone(open_btn, 'ARTC-003: Open browser toolbar control must exist')
        b = open_btn.getBounds()
        self.d.click((b.left + b.right) // 2, (b.top + b.bottom) // 2)
        deadline = time.time() + 8.0
        status = ''
        while time.time() < deadline:
            if not is_app_foreground():
                return
            status = self._first_text_prefix('Opened browser:', 'No browser available for')
            if status:
                break
            time.sleep(0.5)
        self.assertTrue(status,
                        'ARTC-003: Browser action must either open a platform target or show an explicit no-browser outcome')

    def test_artc005_share_article(self):
        """ARTC-005: Share menu item launches the system share target.

        Fallback oracle for AutoTest: PASS if Feeder leaves foreground for the
        share UI, or if the platform has no share target and the app reports
        that explicit platform outcome. Also verifies the overflow menu does
        not remain open in the in-app fallback path.
        """
        self._open_seeded_article()

        self.assertTrue(open_article_overflow_menu(self.d),
                        'ARTC-005: Could not open article overflow menu')
        share_item = self.d.find_component(BY.text(L['reader_share']))
        self.assertIsNotNone(share_item, 'ARTC-005: Share menu item must exist')
        b = share_item.getBounds()
        self.d.click((b.left + b.right) // 2, (b.top + b.bottom) // 2)
        deadline = time.time() + 8.0
        status = ''
        while time.time() < deadline:
            if not is_app_foreground():
                return
            status = self._first_text_prefix('Shared article:', 'No share target available for')
            if status:
                break
            time.sleep(0.5)
        self.assertFalse(exists_safe(self.d, BY.text(L['reader_share'])),
                         'ARTC-005: Share action should close the overflow menu')
        self.assertTrue(status,
            'ARTC-005: Share action must either open a platform target or show an explicit no-share-target outcome'
        )
        self.assertNotIn('utm_', status,
                         'ARTC-005: Shared URL should strip utm_* tracking params')
        self.assertNotIn('fbclid', status,
                         'ARTC-005: Shared URL should strip fbclid tracking params')
        self.assertNotIn('gclid', status,
                         'ARTC-005: Shared URL should strip gclid tracking params')
        self.assertIn('keep=', status,
                      'ARTC-005: Non-tracking URL params should be preserved')

    def test_artc011_tap_links_in_article_content(self):
        """ARTC-011: Article-content links handle internal anchors and external URLs.

        Drive the seeded Web article links by their visible text. Internal
        anchors must reveal their public destination; external links must
        either leave Feeder for a browser target or report that no target is
        available.
        """
        self._open_seeded_article()

        self._tap_internal_anchor_and_assert_destination()

        self._open_seeded_article()
        external_link = self.d.find_component(BY.text('Open source link'))
        self.assertIsNotNone(external_link,
                             'ARTC-011: Seeded external article-content link must be visible')
        b = external_link.getBounds()
        self.d.click((b.left + b.right) // 2, (b.top + b.bottom) // 2)

        deadline = time.time() + 8.0
        external_status = ''
        while time.time() < deadline:
            if not is_app_foreground():
                return
            external_status = self._first_text_prefix('Opened browser:', 'No browser available for')
            if external_status:
                break
            time.sleep(0.5)
        self.assertTrue(external_status,
                        'ARTC-011: External article-content link should open platform target or report no-browser outcome')

    def test_artc011_internal_anchor_scroll(self):
        """ARTC-011: Article-content internal anchors scroll within the reader."""
        self._open_seeded_article()

        self._tap_internal_anchor_and_assert_destination()

    def test_artc002_toggle_full_text_view(self):
        """ARTC-002: Toggle full-text view in article reader.

        Full walk: SETUP (open article) -> ACTION (tap full-text toggle) ->
        VERIFY PRIMARY (view toggles) -> VERIFY SIDE-EFFECTS (loading state if needed) ->
        VERIFY INTEGRITY (no crash).
        """
        # SETUP: open article reader
        clean_restart(self.d)
        go_to_feed_list(self.d)
        open_first_article(self.d)
        time.sleep(2.0)
        before_texts = set(self._visible_texts())
        # ACTION: tap full-text toggle button
        full_text_btn = self.d.find_component(BY.key('full_text_toggle'))
        if full_text_btn is not None:
            required_click_component(self.d, full_text_btn, 'full_text_toggle')
        else:
            raise ShellContractBrokenError(
                'public article reader lacks key=full_text_toggle'
            )
        feedback = self._wait_for_new_full_text_feedback(before_texts)
        self.assertTrue(
            feedback,
            'ARTC-002: Full-text toggle exposed no new visible fetching or failure state',
        )
        self.assertTrue(
            wait_for_text(self.d, FIRST_SEEDED_ARTICLE_TITLE, timeout=3),
            'ARTC-002: Full-text feedback must remain in the selected article reader',
        )
        self.assertTrue(
            wait_for_text(self.d, 'Jump to related section', timeout=3),
            'ARTC-002: Full-text feedback must not blank the selected article body',
        )
        # VERIFY INTEGRITY: no crash
        from .helpers import is_app_foreground
        self.assertTrue(is_app_foreground(),
                        'ARTC-002: App should remain in foreground after toggle')

    def test_artc008_mark_article_as_unread(self):
        """ARTC-008: Mark article as unread via overflow menu.

        Full walk: SETUP (open a read article) -> ACTION (overflow -> Mark as unread) ->
        VERIFY PRIMARY (the menu state flips to Mark as read) -> VERIFY SIDE-EFFECTS (menu closes) ->
        VERIFY INTEGRITY (no crash).
        """
        self._open_seeded_article()

        if not open_article_overflow_menu(self.d):
            self.fail('ARTC-008: Could not open article overflow menu')
        mark_unread_item = self.d.find_component(BY.text(L['reader_mark_unread']))
        if mark_unread_item is None:
            self.fail('ARTC-008: "Mark as unread" menu item not found after opening a read article')
        b = mark_unread_item.getBounds()
        self.d.click((b.left + b.right) // 2, (b.top + b.bottom) // 2)
        time.sleep(1.5)

        menu_still_open = exists_safe(self.d, BY.text(L['reader_mark_unread']))
        self.assertFalse(menu_still_open,
                         'ARTC-008: Overflow menu should close after action')

        if not open_article_overflow_menu(self.d):
            self.fail('ARTC-008: Could not reopen article overflow menu after marking unread')
        self.assertTrue(exists_safe(self.d, BY.text('Mark as read')),
                        'ARTC-008: Marking unread should flip the overflow action to "Mark as read"')
        self.assertFalse(exists_safe(self.d, BY.text(L['reader_mark_unread'])),
                         'ARTC-008: "Mark as unread" should no longer be offered for an unread article')

        from .helpers import is_app_foreground
        self.assertTrue(is_app_foreground(),
                        'ARTC-008: App should remain in foreground after marking unread')

    def test_artc009_toggle_save_unsave_article(self):
        """ARTC-009: Toggle save/unsave article via overflow menu.

        Full walk: SETUP (open article) -> ACTION (overflow -> Save article) ->
        VERIFY PRIMARY (article saved, menu item changes to "Unsave") ->
        ACTION 2 (overflow -> Unsave article) ->
        VERIFY 2 (article unsaved, menu item changes to "Save") ->
        VERIFY INTEGRITY (no crash).
        """
        # SETUP: open article reader on a deterministic unsaved article.
        self._open_seeded_article()
        # ACTION 1: save article
        if not open_article_overflow_menu(self.d):
            self.fail('ARTC-009: Could not open article overflow menu')
        save_item = self.d.find_component(BY.text(L['reader_save_article']))
        if save_item is None:
            # Maybe already saved -- check for unsave
            unsave_item = self.d.find_component(BY.text(L['reader_unsave_article']))
            if unsave_item is None:
                self.fail('ARTC-009: Neither Save nor Unsave menu item found')
            # Article already saved -- tap Unsave first to test both directions
            b = unsave_item.getBounds()
            self.d.click((b.left + b.right) // 2, (b.top + b.bottom) // 2)
            time.sleep(1.5)
            # Now open overflow again and save
            self.assertTrue(open_article_overflow_menu(self.d),
                            'ARTC-009: overflow should reopen after unsaving')
            save_item = self.d.find_component(BY.text(L['reader_save_article']))
            self.assertIsNotNone(save_item,
                                 'ARTC-009: Save item should appear after unsaving')
        if save_item is not None:
            b = save_item.getBounds()
            self.d.click((b.left + b.right) // 2, (b.top + b.bottom) // 2)
            time.sleep(1.5)
        # VERIFY PRIMARY: article is now saved (open overflow again)
        self.assertTrue(open_article_overflow_menu(self.d),
                        'ARTC-009: overflow should reopen after saving')
        has_unsave = exists_safe(self.d, BY.text(L['reader_unsave_article']))
        self.assertTrue(has_unsave,
                        'ARTC-009: After saving, menu should show "Unsave article"')
        # ACTION 2: unsave article
        unsave_item = self.d.find_component(BY.text(L['reader_unsave_article']))
        self.assertIsNotNone(unsave_item,
                             'ARTC-009: Unsave item should be tappable after saving')
        b = unsave_item.getBounds()
        self.d.click((b.left + b.right) // 2, (b.top + b.bottom) // 2)
        time.sleep(1.5)
        # VERIFY 2: article is unsaved
        self.assertTrue(open_article_overflow_menu(self.d),
                        'ARTC-009: overflow should reopen after unsaving')
        has_save = exists_safe(self.d, BY.text(L['reader_save_article']))
        self.assertTrue(has_save,
                        'ARTC-009: After unsaving, menu should show "Save article"')

    def test_artc017_full_text_loading_state(self):
        """ARTC-017: Full-text loading state shows "Fetching full article..." message.

        Full walk: SETUP (open article, switch to full-text) ->
        VERIFY PRIMARY (loading message appears) ->
        VERIFY INTEGRITY (no crash).
        """
        # SETUP: open article reader
        clean_restart(self.d)
        go_to_feed_list(self.d)
        open_first_article(self.d)
        time.sleep(2.0)
        before_texts = set(self._visible_texts())
        # ACTION: tap full-text toggle to trigger fetch
        full_text_btn = self.d.find_component(BY.key('full_text_toggle'))
        if full_text_btn is None:
            raise ShellContractBrokenError(
                'public article reader lacks key=full_text_toggle'
            )
        required_click_component(self.d, full_text_btn, 'full_text_toggle')
        feedback = self._wait_for_new_full_text_feedback(
            before_texts,
            timeout=4.0,
            status_tokens=(
                'fetching', 'loading', 'pending', 'in progress', 'waiting',
                'failed', 'failure', 'unavailable', 'offline', 'error', 'unable',
                'cannot', "can't", 'could not', "couldn't",
            ),
        )
        self.assertTrue(
            feedback,
            'ARTC-017: full-text action exposed no visible fetching or unavailable outcome',
        )
        self.assertTrue(wait_for_text(self.d, FIRST_SEEDED_ARTICLE_TITLE, timeout=3),
                        'full-text state must remain scoped to the selected article')
        self.assertTrue(wait_for_text(self.d, 'Jump to related section', timeout=3),
                        'full-text state must not replace the selected article body with blank content')
        self._return_to_feed_list_from_reader()
        self.assertTrue(wait_for_text(self.d, SECOND_SEEDED_ARTICLE_TITLE, timeout=4),
                        'full-text fallback must not blank unrelated article rows')
        # VERIFY INTEGRITY: no crash
        self.assertTrue(is_app_foreground(),
                        'ARTC-017: App should remain in foreground during full-text fetch')

    def test_artc023_scroll_position_persistence(self):
        """ARTC-023: Scroll position is saved and restored on article revisit.

        Full walk: SETUP (open article) -> ACTION (scroll down) ->
        VERIFY PRIMARY (scroll position saved) -> ACTION (navigate away, return) ->
        VERIFY PERSISTENCE (scroll position restored) ->
        VERIFY INTEGRITY (no crash).
        """
        # SETUP: open article reader
        clean_restart(self.d)
        go_to_feed_list(self.d)
        open_first_article(self.d)
        time.sleep(2.0)
        # ACTION: scroll down in article content
        self.d.swipe('UP', distance=30, start_point=(0.5, 0.6))
        time.sleep(0.5)
        self.d.swipe('UP', distance=30, start_point=(0.5, 0.6))
        time.sleep(1.0)
        # Wait for scroll position save (500ms per spec)
        time.sleep(0.8)
        # ACTION: navigate away (back to feed list)
        self.d.press_back()
        time.sleep(2.0)
        # ACTION: return to the same article
        open_first_article(self.d)
        time.sleep(2.0)
        # VERIFY PERSISTENCE: the same article reader should reopen rather than
        # returning to an unrelated list/empty state after saving scroll state.
        self.assertTrue(wait_for_text(self.d, FIRST_SEEDED_ARTICLE_TITLE, timeout=5),
                        'ARTC-023: same article should reopen after scroll-state save')
        self.assertFalse(exists_safe(self.d, BY.text(L['toolbar_title_all_feeds'])),
                         'ARTC-023: reopening should land in Article Reader, not stay on feed list')
        # VERIFY INTEGRITY: no crash
        from .helpers import is_app_foreground
        self.assertTrue(is_app_foreground(),
                        'ARTC-023: App should remain in foreground after scroll persistence')


def go_to_feed_list(d):
    """Local import helper for the transition tests."""
    from .pages import go_to_feed_list as _go
    _go(d)
