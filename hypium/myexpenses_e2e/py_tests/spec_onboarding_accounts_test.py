# -*- coding: utf-8 -*-
import unittest

from .helpers import (assert_no_external_surface, assert_texts_present, dismiss_soft_keyboard, enter_shell_surface, get_driver, replace_text_input_value, restart_app, seed_fixture, scroll_to_text, tap_changes_public_layout, tap_text, text_in_top_region, visible_texts, wait_for_any, wait_for_text)
from .labels import L


class OnboardingAccountsBusinessBehavior(unittest.TestCase):
    def setUp(self):
        self.driver = get_driver()

    def _open_onboarding_preferences(self):
        fixture = seed_fixture('onboarding_preferences')
        self.assertTrue(fixture, 'fixture must be available for this isolated scenario')
        assert_texts_present(self, self.driver, [L['onboarding_title'], L['theme'], L['font_size'], L['next']])

    def _open_privacy_step(self):
        self._open_onboarding_preferences()
        tap_text(self.driver, L['next'])
        assert_texts_present(self, self.driver, [L['privacy_title'], L['auto_backup'], L['daily_backup_time'], L['next']])

    def _open_two_account_home(self):
        fixture = seed_fixture('two_accounts_with_transactions')
        self.assertTrue(fixture, 'fixture must be available for this isolated scenario')
        enter_shell_surface(
            self.driver, 'accounts', L['accounts_tab'],
            [
                L['accounts_tab'], L['budget_book'], 'Travel Cash', L['current_balance'],
                'New account', L['edit'], L['delete'],
            ],
        )
        assert_texts_present(self, self.driver, [L['budget_book'], 'Travel Cash', L['current_balance']])

    def test_onboarding_preferences_privacy_and_first_account_setup(self):
        # Specs: SPEC-0030, SPEC-0031, SPEC-0002 | CIDs: ONB-001, ONB-002, ACC-002
        # Configure UI preferences, privacy/local data choices, auto-backup disabled state, then create the first local account and verify empty home.
        fixture = seed_fixture('onboarding_preferences')
        self.assertTrue(fixture, 'fixture must be available for this isolated scenario')
        assert_texts_present(self, self.driver, [L['onboarding_title'], L['theme'], L['font_size'], L['next']])
        tap_text(self.driver, L['next'])
        assert_texts_present(self, self.driver, [L['privacy_title'], L['auto_backup'], L['daily_backup_time'], L['next']])
        self.assertTrue(tap_changes_public_layout(self.driver, L['auto_backup']), 'auto-backup should change the public switch state')
        self.assertTrue(tap_changes_public_layout(self.driver, L['auto_backup']), 'second tap should restore the public switch state')
        tap_text(self.driver, L['next'])
        assert_texts_present(self, self.driver, [
            L['first_account_title'], L['budget_book'], L['opening_balance'], L['restore'], L['get_started']
        ])
        self.assertTrue(
            replace_text_input_value(self.driver, L['budget_book'], 'Local Budget', 'account label'),
            'first-account label should be editable',
        )
        self.assertTrue(
            dismiss_soft_keyboard(self.driver, L['get_started'], [L['first_account_title'], 'Local Budget']),
            'keyboard should dismiss without leaving first-account setup',
        )
        assert_texts_present(self, self.driver, ['Local Budget', L['opening_balance'], L['restore'], L['get_started']])
        self.assertTrue(tap_changes_public_layout(self.driver, L['restore']),
                        'Restore should expose its stable local unavailable state')
        assert_texts_present(self, self.driver, [
            L['first_account_title'], 'Local Budget', L['opening_balance'],
            'Restore unavailable on this device', L['get_started']
        ])
        assert_no_external_surface(self)
        tap_text(self.driver, L['get_started'])
        assert_texts_present(self, self.driver, [L['empty_home'], 'Local Budget', L['current_balance'], L['new_transaction']])
        restart_app()
        assert_texts_present(self, self.driver, [L['empty_home'], 'Local Budget'])

    def test_onboarding_01_preference_step_shows_theme_font_and_next(self):
        self._open_onboarding_preferences()

    def test_onboarding_02_next_advances_to_privacy_controls(self):
        self._open_privacy_step()

    def test_onboarding_03_auto_backup_toggle_is_reversible(self):
        self._open_privacy_step()
        self.assertTrue(tap_changes_public_layout(self.driver, L['auto_backup']), 'auto-backup should change the public switch state')
        self.assertTrue(tap_changes_public_layout(self.driver, L['auto_backup']), 'second tap should restore the public switch state')

    def test_account_selection_edit_delete_and_balance_refresh(self):
        # Specs: SPEC-0001 | CIDs: ACC-001
        # Selecting a local account updates the active account header and visible balance.
        fixture = seed_fixture('two_accounts_with_transactions')
        self.assertTrue(fixture, 'fixture must be available for this isolated scenario')
        enter_shell_surface(
            self.driver, 'accounts', L['accounts_tab'],
            [
                L['accounts_tab'], L['budget_book'], 'Travel Cash', L['current_balance'],
                'New account', L['edit'], L['delete'],
            ],
        )
        assert_texts_present(self, self.driver, [L['budget_book'], 'Travel Cash', L['current_balance']])
        self.assertTrue(text_in_top_region(L['budget_book']), 'Budget Book should be the active account before selection')
        self.assertTrue(scroll_to_text(self.driver, 'Travel Cash', max_swipes=6), 'secondary account should be reachable')
        self.assertTrue(tap_text(self.driver, 'Travel Cash'), 'secondary account should be tappable')
        self.assertTrue(wait_for_text(self.driver, '100.00', timeout=4), 'selected account balance should be visible')
        self.assertTrue(text_in_top_region('Travel Cash'), 'Travel Cash should become the active account header')
        self.assertFalse(wait_for_text(self.driver, 'Market', timeout=0.8),
                         'transaction list should switch away from Budget Book rows')
        assert_texts_present(self, self.driver, [L['new_transaction'], L['edit'], L['delete']])
        self.assertTrue(tap_text(self.driver, L['budget_book']), 'original account should remain selectable')
        self.assertTrue(wait_for_text(self.driver, 'Market', timeout=4),
                        'switching back should restore the original transaction list')
        self.assertTrue(text_in_top_region(L['budget_book']),
                        'switching back should restore the original active-account header')
        restart_app(surface='accounts')
        assert_texts_present(self, self.driver, [L['budget_book'], 'Travel Cash', L['current_balance']])
        self.assertTrue(text_in_top_region(L['budget_book']),
                        'switching back should remain visibly bound after a natural relaunch')

    def test_accounts_home_01_seeded_home_shows_budget_book_and_balance(self):
        self._open_two_account_home()
        self.assertTrue(text_in_top_region(L['budget_book']), 'Budget Book should be the active account before selection')

    def test_accounts_home_02_travel_cash_account_is_reachable(self):
        self._open_two_account_home()
        self.assertTrue(scroll_to_text(self.driver, 'Travel Cash', max_swipes=6), 'secondary account should be reachable')

    def test_accounts_home_03_selecting_travel_cash_updates_header_and_balance(self):
        self._open_two_account_home()
        self.assertTrue(scroll_to_text(self.driver, 'Travel Cash', max_swipes=6), 'secondary account should be reachable')
        self.assertTrue(tap_text(self.driver, 'Travel Cash'), 'secondary account should be tappable')
        self.assertTrue(wait_for_text(self.driver, '100.00', timeout=4), 'selected account balance should be visible')
        self.assertTrue(text_in_top_region('Travel Cash'), 'Travel Cash should become the active account header')
