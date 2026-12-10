# -*- coding: utf-8 -*-
"""Strong business-oracle tests for Feeder search/edit feed behavior."""
import time
import unittest

from hypium import BY
from hypium import UiDriver

from .cleanup import clean_restart
from .failure_classification import LocatorOrSyncError
from .helpers import (exists_safe, wait_for_text, wait_for_text_hdc,
                      tap_key_scroll_hdc, dump_elements, enter_url_exact,
                      tap_go_require_acknowledgement,
                      has_semantic_unavailable_error, required_press_back)
from .labels import L
from .pages import go_to_edit_feed, go_to_search_feed


def _set_text(driver: UiDriver, key: str, value: str,
              require_go_enabled: bool = True) -> None:
    enter_url_exact(
        driver, key, value,
        go_key='search_go' if key == 'search_url_input' else None,
        require_go_enabled=require_go_enabled,
    )


def _tap_key_in_viewport(key: str, label: str) -> None:
    if not tap_key_scroll_hdc(key, max_swipes=5):
        raise AssertionError(f'UI_TARGET_NOT_FOUND key={key!r} label={label!r}')


def _semantic_discovery_error_visible(timeout: float = 4.0) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        if has_semantic_unavailable_error([
            elem.get('text', '') for elem in dump_elements() if elem.get('text')
        ]):
            return True
        time.sleep(0.4)
    return False


def _feed_draft_destination_visible(driver: UiDriver,
                                    timeout: float = 5.0) -> bool:
    """A discovered feed opens a new draft, whose title may be Add or Edit feed."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        if driver.find_component(BY.key('feed_url_input')) is not None:
            return True
        time.sleep(0.25)
    return False


def _open_search_feed(driver: UiDriver) -> None:
    go_to_search_feed(driver)
    if driver.find_component(BY.key('search_url_input')) is None:
        raise LocatorOrSyncError(
            'default Add feed navigation did not reach search_url_input'
        )


class SearchEditFeedBusinessBehavior(unittest.TestCase):
    """business_behavior: SRCH/EDIT checks mapped by feeder_005 wrapper."""

    @classmethod
    def setUpClass(cls):
        cls.driver = None

    def setUp(self):
        from .helpers import get_driver
        if self.__class__.driver is None:
            self.__class__.driver = get_driver()
        self.d = self.__class__.driver

    def test_srch001_url_text_field_validation(self):
        """SRCH-001: malformed search URL shows Invalid URL; valid URL clears it."""
        clean_restart(self.d)
        go_to_search_feed(self.d)
        _set_text(self.d, 'search_url_input', 'not a url',
                  require_go_enabled=False)
        self.assertTrue(wait_for_text(self.d, L['edit_invalid_url'], timeout=3),
                        'SRCH-001: malformed URL must show Invalid URL')

        _set_text(self.d, 'search_url_input', 'https://example.com/fixture-feed.html')
        self.assertFalse(exists_safe(self.d, BY.text(L['edit_invalid_url'])),
                         'SRCH-001: valid URL must clear Invalid URL')

    def test_srch002_search_button_triggers_discovery(self):
        """SRCH-002: fixture URL discovery renders a real result card."""
        clean_restart(self.d)
        go_to_search_feed(self.d)
        _set_text(self.d, 'search_url_input', 'https://example.com/fixture-feed.html')
        tap_go_require_acknowledgement(self.d)
        self.assertTrue(wait_for_text(self.d, L['search_fixture_title'], timeout=3),
                        'SRCH-002: discovered fixture feed title must render')
        self.assertTrue(exists_safe(self.d, BY.text(L['search_fixture_url'])),
                        'SRCH-002: discovered fixture feed URL must render')
        self.assertTrue(tap_key_scroll_hdc('subscribe_feed', max_swipes=5),
                        'SRCH-002: keyed Subscribe action must be reachable in the viewport')
        self.assertTrue(_feed_draft_destination_visible(self.d, timeout=5),
                        'SRCH-002: Subscribe must acknowledge delivery by opening Edit Feed')

    def test_srch003_subscribe_opens_edit_feed(self):
        """SRCH-003: Subscribe creates a feed draft and opens Edit Feed."""
        clean_restart(self.d)
        go_to_search_feed(self.d)
        _set_text(self.d, 'search_url_input', 'https://example.com/fixture-feed.html')
        tap_go_require_acknowledgement(self.d)
        self.assertTrue(wait_for_text(self.d, L['search_fixture_title'], timeout=3),
                        'SRCH-003: fixture feed must be discoverable')
        _tap_key_in_viewport('subscribe_feed', L['search_subscribe'])
        self.assertTrue(_feed_draft_destination_visible(self.d, timeout=5),
                        'SRCH-003: Subscribe must navigate to Edit Feed')
        self.assertTrue(wait_for_text_hdc(L['search_fixture_url'], timeout=3) or
                        wait_for_text_hdc(L['search_fixture_title'], timeout=1),
                        'SRCH-003: Edit Feed must carry over discovered feed data')

    def test_search_edit_01_fixture_url_can_be_entered(self):
        _open_search_feed(self.d)
        _set_text(self.d, 'search_url_input', 'https://example.com/fixture-feed.html')
        self.assertFalse(exists_safe(self.d, BY.text(L['edit_invalid_url'])),
                         'fixture feed URL should be accepted by the URL field')
        tap_go_require_acknowledgement(self.d)
        self.assertTrue(wait_for_text(self.d, L['search_fixture_title'], timeout=3),
                        'accepted fixture URL must remain actionable for deterministic discovery')

    def test_search_edit_02_search_renders_discovered_feed(self):
        _open_search_feed(self.d)
        _set_text(self.d, 'search_url_input', 'https://example.com/fixture-feed.html')
        self.assertFalse(exists_safe(self.d, BY.text(L['edit_invalid_url'])),
                         'the deterministic fixture URL must be valid before discovery')
        tap_go_require_acknowledgement(self.d)
        self.assertTrue(wait_for_text(self.d, L['search_fixture_title'], timeout=3))
        self.assertTrue(exists_safe(self.d, BY.text(L['search_fixture_url'])))
        _tap_key_in_viewport('subscribe_feed', L['search_subscribe'])
        self.assertTrue(_feed_draft_destination_visible(self.d, timeout=5),
                        'discovered feed Subscribe action must open Edit Feed')
        required_press_back(self.d, 'return from discovered feed acknowledgement')
        self.assertTrue(wait_for_text_hdc(L['search_fixture_title'], timeout=4),
                        'returning from Edit Feed must restore the discovery result')
        self.assertFalse(exists_safe(self.d, BY.text(L['edit_invalid_url'])),
                         'successful discovery should not leave Invalid URL visible')
        _set_text(self.d, 'search_url_input', 'https://example.invalid/unavailable-feed.xml')
        tap_go_require_acknowledgement(self.d)
        self.assertTrue(_semantic_discovery_error_visible(),
                        'unavailable discovery must expose a semantic feed error')
        self.assertFalse(exists_safe(self.d, BY.text(L['search_fixture_title'])),
                         'an unavailable URL must not be rendered as the fixture feed title')
        self.assertFalse(exists_safe(self.d, BY.text(L['search_subscribe'])),
                         'an unavailable URL must not expose a successful subscription action')
        _set_text(self.d, 'search_url_input', 'https://example.com/fixture-feed.html')
        tap_go_require_acknowledgement(self.d)
        self.assertTrue(wait_for_text(self.d, L['search_fixture_title'], timeout=4),
                        'a later valid discovery must restore the canonical result')
        self.assertTrue(exists_safe(self.d, BY.text(L['search_fixture_url'])),
                        'a later valid discovery must preserve its canonical feed URL')

    def test_search_edit_03_subscribe_opens_edit_feed(self):
        _open_search_feed(self.d)
        _set_text(self.d, 'search_url_input', 'https://example.com/fixture-feed.html')
        tap_go_require_acknowledgement(self.d)
        self.assertTrue(wait_for_text(self.d, L['search_fixture_title'], timeout=3))
        _tap_key_in_viewport('subscribe_feed', L['search_subscribe'])
        self.assertTrue(_feed_draft_destination_visible(self.d, timeout=3))
        self.assertFalse(exists_safe(self.d, BY.text(L['search_subscribe'])),
                         'Subscribe action should navigate away from the search result card')

    def test_search_edit_04_edit_feed_carries_discovered_data(self):
        _open_search_feed(self.d)
        _set_text(self.d, 'search_url_input', 'https://example.com/fixture-feed.html')
        tap_go_require_acknowledgement(self.d)
        self.assertTrue(wait_for_text(self.d, L['search_fixture_title'], timeout=4))
        _tap_key_in_viewport('subscribe_feed', L['search_subscribe'])
        self.assertTrue(_feed_draft_destination_visible(self.d, timeout=5))
        self.assertTrue(wait_for_text_hdc(L['search_fixture_url'], timeout=3),
                        'Edit Feed must carry over the discovered fixture URL')
        title_preserved = wait_for_text_hdc(L['search_fixture_title'], timeout=1)
        self.assertTrue(title_preserved or wait_for_text_hdc(L['search_fixture_url'], timeout=1),
                        'Edit Feed should preserve discovered feed data')
        required_press_back(self.d, 'return from Edit Feed to valid discovery')
        self.assertTrue(wait_for_text_hdc(L['search_fixture_title'], timeout=4),
                        'returning from Edit Feed should restore the valid discovery draft')
        self.assertTrue(wait_for_text_hdc(L['search_fixture_url'], timeout=2),
                        'returning from Edit Feed should not clear the valid fixture URL')
        _tap_key_in_viewport('subscribe_feed', L['search_subscribe'])
        self.assertTrue(_feed_draft_destination_visible(self.d, timeout=4))
        self.assertTrue(wait_for_text_hdc(L['search_fixture_url'], timeout=2),
                        'reopening Edit Feed should keep the latest valid draft')

    def test_srch004_error_add_anyway_opens_edit_feed(self):
        """SRCH-004: unavailable feed search exposes Add anyway recovery."""
        _open_search_feed(self.d)
        unavailable_url = 'https://example.invalid/unavailable-feed.xml'
        _set_text(self.d, 'search_url_input', unavailable_url)
        tap_go_require_acknowledgement(self.d)
        self.assertTrue(_semantic_discovery_error_visible(),
                        'SRCH-004: failed discovery must expose a semantic feed error')
        _tap_key_in_viewport('add_anyway', L['search_add_anyway'])
        self.assertTrue(_feed_draft_destination_visible(self.d, timeout=3),
                        'SRCH-004: Add anyway should navigate to Edit Feed')
        self.assertTrue(wait_for_text_hdc(unavailable_url, timeout=3),
                        'SRCH-004: Edit Feed should preserve the attempted unavailable URL')
        required_press_back(self.d, 'return from unavailable Edit Feed fallback')
        _set_text(self.d, 'search_url_input', 'https://example.com/fixture-feed.html')
        tap_go_require_acknowledgement(self.d)
        self.assertTrue(wait_for_text(self.d, L['search_fixture_title'], timeout=4),
                        'failed discovery must not poison the last valid fixture result')
        self.assertTrue(exists_safe(self.d, BY.text(L['search_fixture_url'])),
                        'valid discovery must remain reconstructable after Add anyway fallback')

    def test_edit001_url_field_validation(self):
        """EDIT-001: Edit Feed URL field shows and clears Invalid URL."""
        clean_restart(self.d)
        go_to_edit_feed(self.d)
        _set_text(self.d, 'feed_url_input', 'invalid')
        self.assertTrue(wait_for_text(self.d, L['edit_invalid_url'], timeout=3),
                        'EDIT-001: malformed Edit Feed URL must show Invalid URL')

        _set_text(self.d, 'feed_url_input', 'https://example.com/fixture-feed.xml')
        self.assertFalse(exists_safe(self.d, BY.text(L['edit_invalid_url'])),
                         'EDIT-001: valid Edit Feed URL must clear Invalid URL')
