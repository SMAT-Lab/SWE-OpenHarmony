# -*- coding: utf-8 -*-
import unittest

from .helpers import (assert_no_external_surface, assert_texts_present, get_driver, restart_app, safe_press_back, seed_fixture, scroll_to_text, tap_changes_public_layout, tap_font_size_stop, tap_text, visible_texts, wait_for_any, wait_for_text)
from .labels import L


class HomeNavigationSettingsNavigationBehavior(unittest.TestCase):
    def setUp(self):
        self.driver = get_driver()

    def test_empty_home_more_sheet_and_settings_navigation(self):
        # Specs: SPEC-0001 | CIDs: ACC-001
        # Verify empty account home, More bottom sheet destinations, Settings page, back/up return, and repeated-tap idempotency.
        fixture = seed_fixture('empty_home')
        self.assertTrue(fixture, 'fixture must be available for this isolated scenario')
        assert_texts_present(self, self.driver, [L['empty_home'], L['more_tab']])
        tap_text(self.driver, L['more_tab'])
        assert_texts_present(self, self.driver, [L['budgeting'], L['parties_debts'], L['settings']])
        tap_text(self.driver, L['settings'])
        assert_texts_present(self, self.driver, [L['settings'], L['data'], L['user_interface']])
        tap_text(self.driver, L['settings'])
        assert_texts_present(self, self.driver, [L['settings']])
        restart_app(surface='home')
        assert_texts_present(self, self.driver, [L['empty_home']])


class HomeNavigationSettingsBusinessBehavior(unittest.TestCase):
    def setUp(self):
        self.driver = get_driver()

    def _open_settings_fixture(self):
        fixture = seed_fixture('settings_defaults')
        self.assertTrue(fixture, 'fixture must be available for this isolated scenario')
        assert_texts_present(self, self.driver, [L['settings'], L['data'], L['user_interface']])

    def test_settings_categories_and_local_preferences_persist(self):
        # Specs: SPEC-0172, SPEC-0173, SPEC-0174, SPEC-0175, SPEC-0176 | CIDs: PRF-001, PRF-002, PRF-003, PRF-004, PRF-005
        # Exercise every settings family named by the public spec and verify persistence.
        cases = [
            ('Theme', 'Theme settings', ['System default', 'Light', 'Dark'], 'Dark', 'Theme: Dark'),
            ('Language', 'Language settings', ['English', 'German'], 'German', 'Language: German'),
            ('Start screen', 'Start screen settings', ['Accounts', 'Transactions'], 'Accounts', 'Start screen: Accounts'),
            ('Account list', 'Account list settings', ['Show balances'], 'Show balances', 'Show balances: Disabled'),
            ('Auto-fill', 'Auto-fill settings', ['Auto-fill amount'], 'Auto-fill amount', 'Auto-fill amount: Enabled'),
            ('Transaction list', 'Transaction list settings', ['Group by date', 'Newest first'], 'Group by date', 'Group by date: Enabled'),
        ]
        seed_fixture('settings_defaults')
        self.assertTrue(tap_text(self.driver, L['user_interface']), 'User interface should be tappable')
        for row, title, options, choice, summary in cases:
            self.assertTrue(scroll_to_text(self.driver, row, max_swipes=6), f'{row} should be reachable')
            self.assertTrue(tap_text(self.driver, row), f'{row} should open its own settings surface')
            assert_texts_present(self, self.driver, [title, *options])
            self.assertTrue(tap_changes_public_layout(self.driver, choice), f'{choice} should update public preference state')
            self.assertTrue(wait_for_text(self.driver, summary, timeout=4), f'{row} should expose its selected summary')
            if not wait_for_text(self.driver, 'User interface settings', timeout=0.8):
                self.assertTrue(safe_press_back(self.driver), f'{row} option surface should support normal back navigation')
            self.assertTrue(wait_for_text(self.driver, 'User interface settings', timeout=4),
                            f'{row} should return to User interface settings')

        restart_app(surface='settings')
        self.assertTrue(tap_text(self.driver, L['user_interface']), 'User interface should remain reachable after relaunch')
        for row, _title, _options, _choice, summary in cases:
            self.assertTrue(scroll_to_text(self.driver, summary, max_swipes=6),
                            f'{row} summary should persist after the shared relaunch')
            self.assertTrue(wait_for_text(self.driver, summary, timeout=2),
                            f'{row} summary should persist after the shared relaunch')

        seed_fixture('settings_defaults')
        for row, summary in [
            (L['backup_restore'], 'Backup / Restore unavailable on this device'),
            (L['print'], 'Print unavailable on this device'),
        ]:
            self.assertTrue(scroll_to_text(self.driver, row, max_swipes=8), f'{row} should be reachable')
            self.assertTrue(tap_changes_public_layout(self.driver, row), f'{row} should change the visible settings surface')
            assert_texts_present(self, self.driver, [summary, L['disabled']])
            assert_no_external_surface(self)

    def test_settings_categories_01_data_and_user_interface_rows_visible(self):
        self._open_settings_fixture()

    def test_settings_categories_02_user_interface_opens_theme_font_size_content(self):
        self._open_settings_fixture()
        self.assertTrue(scroll_to_text(self.driver, L['user_interface'], max_swipes=6), 'User interface row should be reachable')
        self.assertTrue(tap_text(self.driver, L['user_interface']), 'User interface row should be tappable')
        assert_texts_present(self, self.driver, ['User interface settings', 'Theme', 'Font size'])

    def test_settings_categories_03_data_opens_backup_restore_content(self):
        self._open_settings_fixture()
        self.assertTrue(scroll_to_text(self.driver, L['data'], max_swipes=6), 'Data row should be reachable')
        self.assertTrue(tap_text(self.driver, L['data']), 'Data row should be tappable')
        assert_texts_present(self, self.driver, ['Data settings', 'Backup / Restore'])

    def test_settings_categories_04_restart_keeps_category_rows_reachable(self):
        self._open_settings_fixture()
        restart_app(surface='settings')
        assert_texts_present(self, self.driver, [L['settings'], L['data'], L['user_interface']])

    def test_settings_categories_05_font_size_change_keeps_privacy_navigation(self):
        seed_fixture('onboarding_preferences')
        assert_texts_present(self, self.driver, [L['onboarding_title'], L['font_size'], L['next']])
        self.assertTrue(tap_text(self.driver, L['font_size']), 'Font size row should be tappable')
        wait_for_any(self.driver, [L['font_size_small'], L['font_size_large'], L['font_size_extra_large']], timeout=4)
        self.assertTrue(tap_text(self.driver, L['next']), 'Next should remain tappable after font-size interaction')
        self.assertTrue(wait_for_text(self.driver, L['privacy_title'], timeout=5),
                        'font-size interaction must not break onboarding navigation')
