# -*- coding: utf-8 -*-
import unittest

from .helpers import (
    assert_no_external_surface,
    assert_texts_present,
    clear_text_input_value,
    dismiss_soft_keyboard,
    enter_shell_surface,
    get_driver,
    public_checked_states,
    restart_app,
    replace_text_input_value,
    safe_press_back,
    scroll_to_text,
    seed_fixture,
    tap_changes_public_layout,
    tap_text,
    text_in_top_region,
    visible_texts,
    visible_state_signature,
    wait_for_text,
)
from .labels import L


class AtomicInteractionBusinessBehavior(unittest.TestCase):
    def setUp(self):
        self.driver = get_driver()

    def _enter_accounts_surface(self) -> None:
        enter_shell_surface(
            self.driver, 'accounts', L['accounts_tab'],
            [L['accounts_tab'], L['budget_book'], 'New account'],
        )

    def _enter_transactions_surface(self) -> None:
        enter_shell_surface(
            self.driver, 'transactions', L['transactions_tab'],
            [L['transactions_tab'], L['new_transaction'], 'Search', 'Delete transaction'],
        )

    def assert_outcome_after_tap(self, label: str, expected_texts, fixture: str = None) -> None:
        if fixture:
            seed_fixture(fixture)
        if isinstance(expected_texts, str):
            expected_texts = [expected_texts]
        self.assertTrue(scroll_to_text(self.driver, label, max_swipes=8), f'action label should be visible: {label}')
        self.assertTrue(tap_text(self.driver, label), f'action label should be tappable: {label}')
        for expected in expected_texts:
            self.assertTrue(wait_for_text(self.driver, expected, timeout=4), f'expected visible state after action: {expected}')

    def _tap_tab_from_empty_home(self, label: str) -> None:
        seed_fixture('empty_home')
        assert_texts_present(self, self.driver, [L['accounts_tab'], L['transactions_tab'], L['templates_tab'], L['more_tab']])
        self.assertTrue(tap_changes_public_layout(self.driver, label), f'{label} should change the public surface')
        self.assertTrue(text_in_top_region(label), f'{label} should become the visible section title')

    def _transaction_action(self, label: str, expected) -> None:
        self.assert_outcome_after_tap(label, expected, fixture='transaction_crud')

    def _mapping_action(self, label: str, expected) -> None:
        self.assert_outcome_after_tap(label, expected, fixture='transaction_mapping')

    def _open_settings_data(self) -> None:
        seed_fixture('settings_defaults')
        self.assertTrue(tap_text(self.driver, L['data']), 'Data settings should be reachable')
        assert_texts_present(self, self.driver, ['Data settings', 'Auto-backup', 'Backup / Restore'])

    def test_bottom_tabs_accounts_transactions_templates_are_wired(self):
        # Specs: SPEC-0001, SPEC-0005, SPEC-0022, SPEC-0023 | CIDs: ACC-001, TRN-001, TPL-001, TPL-002
        for label, outcome in [
            (L['accounts_tab'], L['accounts_outcome_tab_selected']),
            (L['transactions_tab'], L['transactions_outcome_tab_selected']),
            (L['templates_tab'], L['templates_outcome_tab_selected']),
        ]:
            seed_fixture('empty_home')
            assert_texts_present(self, self.driver, [L['accounts_tab'], L['transactions_tab'], L['templates_tab'], L['more_tab']])
            self.assertTrue(tap_changes_public_layout(self.driver, label), f'{label} should change the public surface')
            self.assertTrue(text_in_top_region(label), f'{label} should become the visible section title')

    def test_bottom_tabs_01_accounts_tab_switches_section(self):
        seed_fixture('empty_home')
        assert_texts_present(self, self.driver, [L['accounts_tab'], L['transactions_tab'], L['templates_tab'], L['more_tab']])
        self.assertTrue(tap_changes_public_layout(self.driver, L['accounts_tab']))
        self.assertTrue(text_in_top_region(L['accounts_tab']))

    def test_bottom_tabs_02_transactions_tab_switches_section(self):
        seed_fixture('empty_home')
        assert_texts_present(self, self.driver, [L['accounts_tab'], L['transactions_tab'], L['templates_tab'], L['more_tab']])
        self.assertTrue(tap_changes_public_layout(self.driver, L['transactions_tab']))
        self.assertTrue(text_in_top_region(L['transactions_tab']))

    def test_bottom_tabs_03_templates_tab_switches_section(self):
        seed_fixture('empty_home')
        assert_texts_present(self, self.driver, [L['accounts_tab'], L['transactions_tab'], L['templates_tab'], L['more_tab']])
        self.assertTrue(tap_changes_public_layout(self.driver, L['templates_tab']))
        self.assertTrue(text_in_top_region(L['templates_tab']))

    def test_bottom_tabs_04_navigation_controls_remain_reachable_after_each_switch(self):
        for label in [L['accounts_tab'], L['transactions_tab'], L['templates_tab']]:
            self._tap_tab_from_empty_home(label)
            assert_texts_present(self, self.driver, [L['accounts_tab'], L['transactions_tab'], L['templates_tab'], L['more_tab']])

    def test_onboarding_preference_controls_emit_specific_outcomes(self):
        # Specs: SPEC-0030, SPEC-0031, SPEC-0316, SPEC-0317 | CIDs: ONB-001, ONB-002, PRF-145, PRF-146
        seed_fixture('onboarding_preferences')
        assert_texts_present(self, self.driver, [L['onboarding_title'], L['theme'], L['font_size']])
        self.assert_outcome_after_tap(L['theme'], L['theme_picker_system'])

    def test_privacy_auto_backup_toggle_updates_exact_state(self):
        # Specs: SPEC-0030 | CIDs: ONB-001
        seed_fixture('privacy_setup')
        assert_texts_present(self, self.driver, [L['privacy_title'], L['auto_backup']])
        initial = visible_state_signature()
        self.assertIn(False, public_checked_states(), 'auto-backup should start unchecked')
        self.assertTrue(tap_changes_public_layout(self.driver, L['auto_backup']), 'auto-backup should change the public switch state')
        self.assertIn(True, public_checked_states(), 'first tap should check auto-backup')
        self.assertTrue(tap_changes_public_layout(self.driver, L['auto_backup']), 'second tap should restore the public switch state')
        self.assertEqual(initial, visible_state_signature(), 'second tap should restore the complete public state')

    def test_settings_auto_backup_01_disabled_state_visible(self):
        self._open_settings_data()
        self.assertIn(False, public_checked_states(), 'public fixture declares auto-backup disabled')

    def test_settings_auto_backup_02_tap_enables_control(self):
        self._open_settings_data()
        self.assertTrue(tap_changes_public_layout(self.driver, L['auto_backup']), 'auto-backup should change the public switch state')
        self.assertIn(True, public_checked_states(), 'first tap should check auto-backup')

    def test_settings_auto_backup_03_second_tap_restores_disabled_state(self):
        self._open_settings_data()
        initial = visible_state_signature()
        self.assertTrue(tap_changes_public_layout(self.driver, L['auto_backup']), 'auto-backup should change the public switch state')
        self.assertTrue(tap_changes_public_layout(self.driver, L['auto_backup']), 'second tap should restore the public switch state')
        self.assertEqual(initial, visible_state_signature(), 'second tap should restore the disabled state')

    def test_settings_auto_backup_04_enabled_state_persists_on_data_surface(self):
        self._open_settings_data()
        self.assertTrue(tap_changes_public_layout(self.driver, L['auto_backup']))
        restart_app(surface='settings')
        self.assertTrue(tap_text(self.driver, L['data']), 'Data settings should remain reachable after relaunch')
        assert_texts_present(self, self.driver, ['Data settings', L['auto_backup']])
        self.assertIn(True, public_checked_states(), 'enabled auto-backup should persist after relaunch')
        assert_no_external_surface(self)

    def test_settings_auto_backup_05_control_is_reversible_not_static(self):
        self._open_settings_data()
        initial = visible_state_signature()
        self.assertTrue(tap_changes_public_layout(self.driver, L['auto_backup']), 'auto-backup should change the public switch state')
        self.assertTrue(tap_changes_public_layout(self.driver, L['auto_backup']), 'second tap should restore the original public switch state')
        self.assertEqual(initial, visible_state_signature(), 'toggle must be reversible rather than a static message')
        assert_texts_present(self, self.driver, ['Data settings', L['auto_backup']])

    def test_shortcuts_01_first_account_shows_currency_and_more_options(self):
        seed_fixture('first_account_setup')
        assert_texts_present(self, self.driver, [L['first_account_title'], L['currency'], L['more_options']])

    def test_shortcuts_02_currency_opens_us_dollar_picker(self):
        seed_fixture('first_account_setup')
        self.assertTrue(tap_changes_public_layout(self.driver, L['currency']), 'currency should open a public picker')
        assert_texts_present(self, self.driver, ['US Dollar', 'Euro'], timeout=4)

    def test_shortcuts_03_back_from_currency_keeps_account_context(self):
        seed_fixture('first_account_setup')
        self.assertTrue(
            replace_text_input_value(self.driver, L['budget_book'], 'Trip Budget', 'account label'),
            'account label should be editable',
        )
        self.assertTrue(tap_changes_public_layout(self.driver, L['currency']), 'currency should open a public picker')
        assert_texts_present(self, self.driver, ['US Dollar', 'Euro'], timeout=4)
        self.assertTrue(safe_press_back(self.driver), 'currency picker should support normal back navigation')
        assert_texts_present(self, self.driver, ['Trip Budget', L['currency'], L['more_options']])

    def test_shortcuts_04_more_options_expands_without_currency_picker(self):
        seed_fixture('first_account_setup')
        self.assertTrue(tap_changes_public_layout(self.driver, L['more_options']), 'more options should visibly expand the account form')
        assert_texts_present(self, self.driver, [
            L['currency'], L['more_options'], 'Account type', 'Group', 'Exclude from totals'
        ])
        self.assertFalse(
            wait_for_text(self.driver, 'Euro', timeout=0.8),
            'More options must not open or reuse the currency picker',
        )

    def test_home_transaction_actions_have_distinct_outcomes(self):
        # Specs: SPEC-0005, SPEC-0006, SPEC-0009, SPEC-0011, SPEC-0012, SPEC-0014
        # CIDs: TRN-001, TRN-002, TRN-005, TRN-007, TRN-008, TRN-010
        for label in [
            L['new_transaction'], 'Market', 'Delete transaction', 'Search',
            'Link transfer', 'Tags', 'Sort',
        ]:
            fixture = 'transaction_mapping' if label in ['Link transfer', 'Tags', 'Sort'] else 'transaction_crud'
            expected = {
                L['new_transaction']: ['Expense', 'Save'],
                'Market': ['Save'],
                'Delete transaction': ['Confirm'],
                'Search': ['Filter'],
                'Link transfer': ['Transfer'],
                'Tags': ['reimbursable'],
                'Sort': ['Date'],
            }[label]
            self.assert_outcome_after_tap(label, expected, fixture=fixture)

    def test_transaction_create_edit_delete_search_outcomes(self):
        # Specs: SPEC-0005, SPEC-0006, SPEC-0007, SPEC-0008, SPEC-0012, SPEC-0013
        # CIDs: TRN-001, TRN-002, TRN-003, TRN-004, TRN-008, TRN-009
        for label, expected in [
            (L['new_transaction'], ['Expense', 'Save']),
            ('Market', ['Save']),
            ('Delete transaction', ['Confirm']),
            ('Search', ['Filter']),
        ]:
            self.assert_outcome_after_tap(label, expected, fixture='transaction_crud')

    def test_transactions_01_new_transaction_opens_expense_save_state(self):
        seed_fixture('transaction_crud')
        self._enter_transactions_surface()
        assert_texts_present(self, self.driver, ['Market', '-12.50'])
        self.assertTrue(tap_text(self.driver, L['new_transaction']), 'New Transaction should be tappable')
        assert_texts_present(
            self, self.driver,
            ['Expense', 'Payee', 'Amount', L['budget_book'], L['save'], L['cancel']],
        )
        self.assertTrue(
            text_in_top_region(L['budget_book']),
            'New Transaction should visibly retain the active Budget Book account binding',
        )
        self.assertTrue(
            replace_text_input_value(self.driver, '', 'Cafe', 'payee'),
            'payee should be editable',
        )
        self.assertTrue(dismiss_soft_keyboard(self.driver, L['save'], ['Expense', 'Payee', 'Amount']),
                        'Save should remain reachable after text input')
        self.assertTrue(tap_text(self.driver, L['save']), 'new transaction should be saveable')
        assert_texts_present(self, self.driver, ['Market', '-12.50', 'Cafe', '-5.00'], timeout=4)
        restart_app(surface='transactions')
        assert_texts_present(self, self.driver, ['Market', '-12.50', 'Cafe', '-5.00'], timeout=4)

    def test_transactions_02_market_transaction_opens_edit_save_state(self):
        seed_fixture('transaction_crud')
        self._enter_transactions_surface()
        self.assertTrue(tap_text(self.driver, 'Market'), 'seeded transaction should be tappable')
        assert_texts_present(self, self.driver, ['Edit transaction', 'Market', L['save'], L['cancel']])
        self.assertTrue(
            replace_text_input_value(self.driver, 'Market', 'Corner Market', 'payee'),
            'payee should be editable',
        )
        self.assertTrue(dismiss_soft_keyboard(self.driver, L['save'], ['Edit transaction', 'Payee', 'Amount']),
                        'Save should remain reachable after text input')
        self.assertTrue(tap_text(self.driver, L['save']), 'edited transaction should be saveable')
        assert_texts_present(self, self.driver, ['Corner Market', '-12.50'], timeout=4)
        self.assertFalse(wait_for_text(self.driver, 'Market', timeout=0.8),
                         'editing must replace the original row instead of inserting another transaction')
        restart_app(surface='transactions')
        assert_texts_present(self, self.driver, ['Corner Market', '-12.50'], timeout=4)
        self.assertFalse(wait_for_text(self.driver, 'Market', timeout=0.8),
                         'the replaced transaction label must stay absent after relaunch')

    def test_transactions_03_delete_transaction_opens_confirmation(self):
        seed_fixture('transaction_crud')
        self._enter_transactions_surface()
        self.assertTrue(tap_text(self.driver, 'Delete transaction'), 'delete action should be tappable')
        assert_texts_present(self, self.driver, ['Delete transaction', L['confirm'], L['cancel']])
        self.assertTrue(tap_text(self.driver, L['confirm']), 'transaction deletion should be confirmable')
        self.assertFalse(wait_for_text(self.driver, 'Market', timeout=0.8), 'deleted transaction should leave the list')
        assert_texts_present(self, self.driver, [L['transactions_tab'], L['new_transaction'], 'Search'])
        self.assertTrue(wait_for_text(self.driver, 'Undo', timeout=4), 'deletion should expose an undelete action')
        self.assertTrue(tap_text(self.driver, 'Undo'), 'deleted transaction should be restorable')
        assert_texts_present(self, self.driver, ['Market', '-12.50'], timeout=4)

    def test_transactions_04_search_opens_filter_state(self):
        seed_fixture('transaction_crud')
        self._enter_transactions_surface()
        self.assertTrue(tap_text(self.driver, 'Search'), 'Search should be tappable')
        assert_texts_present(self, self.driver, ['Search transactions', 'Filter', 'Apply'])
        self.assertTrue(
            replace_text_input_value(self.driver, '', 'Market', 'transaction filter query'),
            'filter query should be editable',
        )
        self.assertTrue(dismiss_soft_keyboard(self.driver, 'Apply', ['Search transactions', 'Filter']))
        self.assertTrue(tap_text(self.driver, 'Apply'), 'filter should be applicable')
        self.assertTrue(wait_for_text(self.driver, 'Market', timeout=4), 'matching row should remain visible')
        self.assertTrue(tap_text(self.driver, 'Search'), 'Search should remain reachable')
        self.assertTrue(
            replace_text_input_value(
                self.driver, 'Market', 'No matching transaction', 'transaction filter query',
            ),
            'filter query should be replaceable',
        )
        self.assertTrue(dismiss_soft_keyboard(self.driver, 'Apply', ['Search transactions', 'Filter']))
        self.assertTrue(tap_text(self.driver, 'Apply'), 'replacement filter should be applicable')
        self.assertFalse(wait_for_text(self.driver, 'Market', timeout=0.8), 'non-matching row should be filtered out')

    def test_transactions_05_create_edit_delete_search_surfaces_are_distinct(self):
        self.assert_outcome_after_tap(L['new_transaction'], ['Expense', 'Save'], fixture='transaction_crud')
        self.assertFalse(wait_for_text(self.driver, 'Confirm', timeout=0.8), 'Create must not reuse delete confirmation')
        self.assertFalse(wait_for_text(self.driver, 'Filter', timeout=0.8), 'Create must not reuse filter state')

        self.assert_outcome_after_tap('Market', ['Save'], fixture='transaction_crud')
        self.assertFalse(wait_for_text(self.driver, 'Confirm', timeout=0.8), 'Edit must not reuse delete confirmation')
        self.assertFalse(wait_for_text(self.driver, 'Filter', timeout=0.8), 'Edit must not reuse filter state')

        self.assert_outcome_after_tap('Delete transaction', ['Confirm'], fixture='transaction_crud')
        self.assertFalse(wait_for_text(self.driver, 'Save', timeout=0.8), 'Delete must not reuse create/edit state')
        self.assertFalse(wait_for_text(self.driver, 'Filter', timeout=0.8), 'Delete must not reuse filter state')

        self.assert_outcome_after_tap('Search', ['Filter'], fixture='transaction_crud')
        self.assertFalse(wait_for_text(self.driver, 'Save', timeout=0.8), 'Search must not reuse create/edit state')
        self.assertFalse(wait_for_text(self.driver, 'Confirm', timeout=0.8), 'Search must not reuse delete confirmation')

    def test_transfer_tags_sort_actions_have_distinct_outcomes(self):
        # Specs: SPEC-0009, SPEC-0011, SPEC-0014
        # CIDs: TRN-005, TRN-007, TRN-010
        for label, expected in [
            ('Link transfer', ['Transfer']),
            ('Tags', ['reimbursable']),
            ('Sort', ['Date']),
        ]:
            self.assert_outcome_after_tap(label, expected, fixture='transaction_mapping')

    def test_transfer_tags_sort_01_link_transfer_opens_matching_surface(self):
        self.assert_outcome_after_tap('Link transfer', ['Transfer'], fixture='transaction_mapping')

    def test_transfer_tags_sort_02_tags_open_reimbursable_selection(self):
        self.assert_outcome_after_tap('Tags', ['reimbursable'], fixture='transaction_mapping')

    def test_transfer_tags_sort_03_sort_opens_date_sort_controls(self):
        self.assert_outcome_after_tap('Sort', ['Date'], fixture='transaction_mapping')

    def test_transfer_tags_sort_04_remap_updates_selected_rows(self):
        seed_fixture('transaction_mapping')
        self.assertTrue(tap_text(self.driver, 'Remap'), 'Remap control should be tappable')
        assert_texts_present(self, self.driver, [
            'Outgoing transfer candidate', 'Incoming transfer candidate', 'Category', 'Transport', 'Apply'
        ])
        self.assertTrue(tap_text(self.driver, 'Outgoing transfer candidate'), 'outgoing row should be selectable')
        self.assertTrue(tap_text(self.driver, 'Incoming transfer candidate'), 'incoming row should be selectable')
        self.assertTrue(tap_text(self.driver, 'Category'), 'remap field should be selectable')
        self.assertTrue(tap_text(self.driver, 'Transport'), 'remap value should be selectable')
        self.assertTrue(tap_text(self.driver, 'Apply'), 'remap should be applicable')
        self.assertTrue(tap_text(self.driver, 'Outgoing transfer candidate'), 'outgoing row should reopen')
        self.assertTrue(wait_for_text(self.driver, 'Transport', timeout=4),
                        'outgoing row should expose its remapped category')
        restart_app(surface='transactions')
        self.assertTrue(tap_text(self.driver, 'Incoming transfer candidate'), 'incoming row should reopen')
        self.assertTrue(wait_for_text(self.driver, 'Transport', timeout=4),
                        'incoming row should expose its remapped category after relaunch')

    def test_transfer_tags_sort_05_transfer_surface_keeps_seeded_pair_context(self):
        seed_fixture('transaction_mapping')
        assert_texts_present(self, self.driver, [
            'Outgoing transfer candidate',
            'Incoming transfer candidate',
            '-25.00',
            '25.00',
        ])
        self.assertTrue(tap_text(self.driver, 'Link transfer'), 'Link transfer control should be tappable')
        assert_texts_present(self, self.driver, [
            'Transfer',
            'Outgoing transfer candidate',
            'Incoming transfer candidate',
            '-25.00',
            '25.00',
        ])

    def test_transfer_tags_sort_06_tags_and_sort_are_distinct_local_metadata_surfaces(self):
        seed_fixture('transaction_mapping')
        self.assertTrue(tap_text(self.driver, 'Tags'), 'Tags control should be tappable')
        self.assertTrue(wait_for_text(self.driver, 'reimbursable', timeout=4),
                        'Tags should expose the seeded reimbursable transaction metadata')
        self.assertFalse(wait_for_text(self.driver, 'Transfer', timeout=0.8),
                         'Tags must not reuse the transfer action state')

        seed_fixture('transaction_mapping')
        self.assertTrue(tap_text(self.driver, 'Sort'), 'Sort control should be tappable')
        self.assertTrue(wait_for_text(self.driver, 'Date', timeout=4),
                        'Sort should expose Date as a local transaction sort key')
        self.assertFalse(wait_for_text(self.driver, 'reimbursable', timeout=0.8),
                         'Sort must not reuse the tag-selection state')

    def test_transfer_tags_sort_07_linked_transfer_pair_persists_after_relaunch(self):
        seed_fixture('transaction_mapping')
        self.assertTrue(tap_text(self.driver, 'Link transfer'), 'Link transfer control should be tappable')
        assert_texts_present(self, self.driver, [
            'Transfer',
            'Outgoing transfer candidate',
            'Incoming transfer candidate',
            '-25.00',
            '25.00',
        ])
        self.assertTrue(tap_text(self.driver, 'Incoming transfer candidate'), 'matching row should be selectable')
        self.assertTrue(tap_text(self.driver, 'Link'), 'selected transfer pair should be linkable')
        self.assertTrue(wait_for_text(self.driver, 'Unlink transfer', timeout=4),
                        'linked pair should expose the inverse action')

        restart_app(surface='transactions')
        assert_texts_present(self, self.driver, [
            'Unlink transfer',
            'Outgoing transfer candidate',
            'Incoming transfer candidate',
            '-25.00',
            '25.00',
        ])

    def test_transfer_tags_sort_08_reimbursable_tag_assignment_persists_after_relaunch(self):
        seed_fixture('transaction_mapping')
        self.assertFalse(wait_for_text(self.driver, 'reimbursable', timeout=0.8),
                         'mapped transactions must start without the reimbursable assignment')
        self.assertTrue(tap_text(self.driver, 'Tags'), 'Tags control should be tappable')
        self.assertTrue(wait_for_text(self.driver, 'reimbursable', timeout=4),
                        'Tags should expose the seeded reimbursable transaction metadata before relaunch')
        self.assertTrue(tap_text(self.driver, 'reimbursable'), 'reimbursable tag should be assignable')

        restart_app(surface='transactions')
        mapped = visible_texts()
        self.assertIn('Outgoing transfer candidate', mapped,
                      'tag assignment removed the outgoing transaction row')
        self.assertIn('Incoming transfer candidate', mapped,
                      'tag assignment removed the unrelated incoming transaction row')
        outgoing_index = mapped.index('Outgoing transfer candidate')
        incoming_index = mapped.index('Incoming transfer candidate')
        tag_indices = [
            index for index, value in enumerate(mapped)
            if 'reimbursable' in value.lower()
        ]
        self.assertTrue(tag_indices, 'assigned reimbursable tag should persist after relaunch')
        self.assertTrue(
            any(outgoing_index < index < incoming_index for index in tag_indices),
            'reimbursable was not rendered inside the outgoing transaction row',
        )

    def test_transfer_tags_sort_09_date_sort_context_persists_after_relaunch(self):
        seed_fixture('transaction_mapping')
        before = visible_texts()
        self.assertLess(before.index('Outgoing transfer candidate'), before.index('Incoming transfer candidate'),
                        'fixture order should make the sort mutation observable')
        self.assertTrue(tap_text(self.driver, 'Sort'), 'Sort control should be tappable')
        self.assertTrue(wait_for_text(self.driver, 'Date', timeout=4),
                        'Sort should expose Date before relaunch')
        self.assertTrue(tap_text(self.driver, 'Date'), 'Date sort should be selectable')

        restart_app(surface='transactions')
        after = visible_texts()
        self.assertIn('Outgoing transfer candidate', after,
                      'date sort lost the outgoing transaction after relaunch')
        self.assertIn('Incoming transfer candidate', after,
                      'date sort lost the incoming transaction after relaunch')
        self.assertLess(after.index('Incoming transfer candidate'), after.index('Outgoing transfer candidate'),
                        'ascending Date order should persist after relaunch')

    def test_account_edit_delete_actions_have_distinct_outcomes(self):
        # Specs: SPEC-0003, SPEC-0004 | CIDs: ACC-003, ACC-004
        self.assert_outcome_after_tap(L['edit'], [L['save'], L['cancel']], fixture='two_accounts_with_transactions')
        self.assert_outcome_after_tap(L['delete'], [L['confirm'], L['cancel']], fixture='two_accounts_with_transactions')

    def test_account_actions_01_create_account_validates_and_persists(self):
        seed_fixture('empty_home')
        self._enter_accounts_surface()
        self.assertTrue(tap_text(self.driver, 'New account'), 'New account should be tappable')
        assert_texts_present(self, self.driver, ['Label', L['currency'], L['opening_balance'], L['save']])
        self.assertTrue(
            replace_text_input_value(self.driver, '', 'Rejected Wallet', 'account label'),
            'account label should accept a candidate before empty validation',
        )
        self.assertTrue(
            clear_text_input_value(self.driver, 'Rejected Wallet', 'account label'),
            'account label should be clearable',
        )
        self.assertTrue(dismiss_soft_keyboard(self.driver, L['save'], ['New account', 'Label']))
        self.assertTrue(tap_text(self.driver, L['save']), 'empty account Save should be actionable')
        assert_texts_present(self, self.driver, ['Label', L['save']], timeout=4)
        self.assertFalse(wait_for_text(self.driver, 'Rejected Wallet', timeout=0.8),
                         'empty label must not create the rejected candidate row')
        self.assertTrue(
            replace_text_input_value(self.driver, '', 'Daily Wallet', 'account label'),
            'account label should be editable',
        )
        self.assertTrue(dismiss_soft_keyboard(self.driver, L['save'], ['New account', 'Label']))
        self.assertTrue(tap_text(self.driver, L['save']), 'account form should be saveable')
        self.assertTrue(wait_for_text(self.driver, 'Daily Wallet', timeout=4), 'created account should appear in the list')
        restart_app(surface='accounts')
        self.assertTrue(wait_for_text(self.driver, 'Daily Wallet', timeout=4), 'created account should persist after relaunch')

    def test_account_actions_02_edit_saves_same_account_and_persists(self):
        seed_fixture('two_accounts_with_transactions')
        self._enter_accounts_surface()
        self.assertTrue(tap_text(self.driver, 'Travel Cash'), 'secondary account should be selectable')
        self.assertTrue(scroll_to_text(self.driver, L['edit'], max_swipes=8), 'Edit action should be reachable')
        self.assertTrue(tap_text(self.driver, L['edit']), 'Edit should be tappable')
        assert_texts_present(self, self.driver, ['Travel Cash', 'Label', L['save'], L['cancel']])
        self.assertTrue(
            replace_text_input_value(self.driver, 'Travel Cash', 'Trip Wallet', 'account label'),
            'account label should be editable',
        )
        self.assertTrue(dismiss_soft_keyboard(self.driver, L['save'], ['Edit account', 'Label']))
        self.assertTrue(tap_text(self.driver, L['save']), 'edited account should be saveable')
        self.assertTrue(wait_for_text(self.driver, 'Trip Wallet', timeout=4), 'edited account should keep its row identity')
        self.assertFalse(wait_for_text(self.driver, 'Travel Cash', timeout=0.8), 'old account label should be replaced')
        assert_texts_present(self, self.driver, [L['budget_book'], 'Market', '-12.50'])
        restart_app(surface='accounts')
        self.assertTrue(wait_for_text(self.driver, 'Trip Wallet', timeout=4), 'account edit should persist after relaunch')

    def test_account_actions_03_empty_account_name_is_not_saved(self):
        seed_fixture('empty_home')
        self.assertTrue(tap_text(self.driver, L['accounts_tab']), 'Accounts should be reachable')
        self.assertTrue(tap_text(self.driver, 'New account'), 'New account should be tappable')
        self.assertTrue(
            clear_text_input_value(self.driver, '', 'account label'),
            'account label should be clearable',
        )
        self.assertTrue(tap_changes_public_layout(self.driver, L['save']),
                        'invalid Save should expose a visible validation state')
        assert_texts_present(self, self.driver, ['Label', L['save']], timeout=4)
        self.assertFalse(wait_for_text(self.driver, 'Daily Wallet', timeout=0.8), 'empty account must not create a row')

    def test_account_actions_04_delete_confirms_removal_and_persists(self):
        seed_fixture('two_accounts_with_transactions')
        self._enter_accounts_surface()
        self.assertTrue(tap_text(self.driver, 'Travel Cash'), 'secondary account should be selectable')
        self.assertTrue(scroll_to_text(self.driver, L['delete'], max_swipes=8), 'Delete action should be reachable')
        self.assertTrue(tap_text(self.driver, L['delete']), 'Delete should be tappable')
        assert_texts_present(self, self.driver, [L['confirm'], L['cancel']])
        self.assertTrue(tap_text(self.driver, L['confirm']), 'account deletion should be confirmable')
        self.assertFalse(wait_for_text(self.driver, 'Travel Cash', timeout=0.8), 'deleted account should leave the list')
        assert_texts_present(self, self.driver, [L['budget_book'], L['current_balance'], 'Market', '-12.50'])
        self.assertTrue(text_in_top_region(L['budget_book']),
                        'a valid remaining account should become the active account')
        restart_app(surface='accounts')
        self.assertFalse(wait_for_text(self.driver, 'Travel Cash', timeout=0.8), 'account deletion should persist')
        assert_texts_present(self, self.driver, [L['budget_book'], L['current_balance'], 'Market', '-12.50'])

    def test_account_actions_05_edit_and_delete_outcomes_are_distinct(self):
        self.assert_outcome_after_tap(L['edit'], [L['save'], L['cancel']], fixture='two_accounts_with_transactions')
        self.assertFalse(wait_for_text(self.driver, L['confirm'], timeout=0.8), 'Edit must not show delete confirmation')
        self.assert_outcome_after_tap(L['delete'], [L['confirm'], L['cancel']], fixture='two_accounts_with_transactions')
        self.assertFalse(wait_for_text(self.driver, L['save'], timeout=0.8), 'Delete must not show edit form')

    def test_settings_category_rows_emit_distinct_outcomes(self):
        # Specs: SPEC-0172, SPEC-0173, SPEC-0174 | CIDs: PRF-001, PRF-002, PRF-003
        self.assert_outcome_after_tap(L['data'], ['Data settings', 'Backup / Restore'], fixture='settings_defaults')
        self.assert_outcome_after_tap(L['user_interface'], ['User interface settings', 'Theme', 'Font size'], fixture='settings_defaults')
