# -*- coding: utf-8 -*-
import unittest

from .helpers import (assert_no_external_surface, assert_texts_present, dismiss_soft_keyboard, enter_shell_surface, get_driver, replace_text_input_value, restart_app, seed_fixture, scroll_to_text, tap_changes_public_layout, tap_text, visible_texts, wait_for_any, wait_for_text)
from .labels import L


class TransactionsMasterDataBusinessBehavior(unittest.TestCase):
    def setUp(self):
        self.driver = get_driver()

    def test_transaction_create_edit_delete_undelete_and_filter(self):
        # Specs: SPEC-0005, SPEC-0006, SPEC-0007, SPEC-0008, SPEC-0012, SPEC-0013 | CIDs: TRN-001, TRN-002, TRN-003, TRN-004, TRN-008, TRN-009
        # Delete, undelete, filter, and relaunch from one isolated public baseline.
        fixture = seed_fixture('transaction_crud')
        self.assertTrue(fixture, 'fixture must be available for this isolated scenario')
        enter_shell_surface(
            self.driver, 'transactions', L['transactions_tab'],
            [L['transactions_tab'], L['new_transaction'], 'Search', 'Delete transaction'],
        )
        assert_texts_present(
            self,
            self.driver,
            [L['transactions_tab'], L['new_transaction'], 'Market', '-12.50', 'Search'],
        )
        row_text = ' '.join(visible_texts())
        for token in ('Food', 'Market', 'Cash', 'groceries'):
            self.assertIn(token, row_text, f'seeded transaction should expose public {token} context')
        self.assertTrue(scroll_to_text(self.driver, 'Delete transaction', max_swipes=6),
                        'delete transaction action should be reachable with seeded transaction data')
        self.assertTrue(tap_text(self.driver, 'Delete transaction'), 'delete action should be tappable')
        self.assertTrue(tap_text(self.driver, L['confirm']), 'delete should be confirmable')
        self.assertFalse(wait_for_text(self.driver, 'Market', timeout=0.8),
                         'the exact selected transaction should leave the list')
        assert_texts_present(self, self.driver, [L['transactions_tab'], L['new_transaction'], 'Search'])
        self.assertTrue(wait_for_text(self.driver, 'Undo', timeout=4), 'delete should expose undelete')
        self.assertTrue(tap_text(self.driver, 'Undo'), 'undelete should restore the row')
        assert_texts_present(self, self.driver, ['Market', '-12.50'], timeout=4)
        self.assertTrue(tap_text(self.driver, 'Search'), 'Search should be reachable')
        self.assertTrue(
            replace_text_input_value(self.driver, '', 'Market', 'transaction filter query'),
            'filter query should be editable',
        )
        self.assertTrue(dismiss_soft_keyboard(self.driver, 'Apply', ['Search transactions', 'Filter']))
        self.assertTrue(tap_text(self.driver, 'Apply'), 'filter should be applicable')
        assert_texts_present(self, self.driver, ['Market', '-12.50'], timeout=4)
        restart_app(surface='transactions')
        assert_texts_present(self, self.driver, [L['transactions_tab'], L['new_transaction'], 'Market', '-12.50'])

    def test_transaction_transfer_remap_tags_sort_group(self):
        # Specs: SPEC-0009, SPEC-0010, SPEC-0011, SPEC-0014 | CIDs: TRN-005, TRN-006, TRN-007, TRN-010
        # Render compatible transfer rows and expose transfer/tag/sort actions from seeded state.
        fixture = seed_fixture('transaction_mapping')
        self.assertTrue(fixture, 'fixture must be available for this isolated scenario')
        assert_texts_present(
            self,
            self.driver,
            ['Outgoing transfer candidate', '-25.00', 'Incoming transfer candidate', '25.00', 'Link transfer'],
        )
        for label in ['Link transfer', 'Tags', 'Sort']:
            self.assertTrue(scroll_to_text(self.driver, label, max_swipes=6),
                            f'{label} action should be reachable with seeded transfer data')
        restart_app(surface='transactions')
        assert_texts_present(self, self.driver, ['Outgoing transfer candidate', 'Incoming transfer candidate'])

    def test_master_data_category_and_tag_sections_are_type_scoped(self):
        fixture = seed_fixture('master_data_crud')
        self.assertTrue(fixture, 'fixture must be available for this isolated scenario')
        assert_texts_present(self, self.driver, ['Data', 'Categories', 'Food', 'Groceries', 'Transport', 'Tags', 'work'], timeout=1.5)
        self.assertTrue(tap_changes_public_layout(self.driver, 'Categories'), 'categories section should open')
        assert_texts_present(self, self.driver, ['Categories', 'Food', 'Groceries', 'Transport'], timeout=1.5)
        self.assertFalse(wait_for_text(self.driver, 'work', timeout=0.8), 'category section should filter out tag rows')
        self.assertTrue(seed_fixture('master_data_crud'))
        self.assertTrue(scroll_to_text(self.driver, 'Tags', max_swipes=6), 'tags section should be reachable')
        self.assertTrue(tap_changes_public_layout(self.driver, 'Tags'), 'tags section should open')
        assert_texts_present(self, self.driver, ['Tags', 'work'], timeout=1.5)
        self.assertFalse(wait_for_text(self.driver, 'Food', timeout=0.8), 'tag section should filter out category rows')

    def test_master_data_payee_and_payment_method_sections_are_type_scoped(self):
        fixture = seed_fixture('master_data_crud')
        self.assertTrue(fixture, 'fixture must be available for this isolated scenario')
        assert_texts_present(self, self.driver, ['Payees', 'Market', 'Payment methods', 'Cash'], timeout=1.5)
        self.assertTrue(tap_changes_public_layout(self.driver, 'Payees'), 'payees section should open')
        assert_texts_present(self, self.driver, ['Payees', 'Market'], timeout=1.5)
        self.assertFalse(wait_for_text(self.driver, 'Cash', timeout=0.8), 'payee section should filter out payment methods')
        seed_fixture('master_data_crud')
        self.assertTrue(scroll_to_text(self.driver, 'Payment methods', max_swipes=6), 'payment methods section should be reachable')
        self.assertTrue(tap_changes_public_layout(self.driver, 'Payment methods'), 'payment methods section should open')
        assert_texts_present(self, self.driver, ['Payment methods', 'Cash'], timeout=1.5)
        self.assertFalse(wait_for_text(self.driver, 'Market', timeout=0.8), 'method section should filter out payees')

    def test_transaction_tag_assignment_persists_without_context_loss(self):
        fixture = seed_fixture('transaction_crud')
        self.assertTrue(fixture, 'fixture must be available for this isolated scenario')
        txn = fixture['transactions'][0]
        expected = [txn['payee'], txn['method'], txn['tags'][0], txn['amount']]
        assert_texts_present(self, self.driver, expected, timeout=2)
        self.assertTrue(tap_text(self.driver, txn['title']), 'seeded transaction should be editable')
        assert_texts_present(self, self.driver, expected, timeout=2)
        self.assertFalse(wait_for_text(self.driver, 'work', timeout=0.8),
                         'work tag must not already be assigned before the tested action')
        self.assertTrue(tap_text(self.driver, 'Tags'), 'tag picker should be reachable from the transaction')
        self.assertTrue(wait_for_text(self.driver, 'work', timeout=4), 'public work tag should be selectable')
        self.assertTrue(tap_text(self.driver, 'work'), 'work tag should be assignable')
        self.assertTrue(tap_text(self.driver, L['save']), 'tag assignment should save with the transaction')
        assert_texts_present(self, self.driver, ['Transactions', txn['payee'], txn['method'], 'work', txn['amount']], timeout=4)
        restart_app(surface='transactions')
        assert_texts_present(self, self.driver, [txn['payee'], txn['method'], 'work', txn['amount']], timeout=4)
        self.assertTrue(tap_text(self.driver, txn['title']), 'same transaction should reopen after relaunch')
        assert_texts_present(self, self.driver, [txn['payee'], txn['method'], 'work', txn['amount']], timeout=4)

    def test_budgeting_seeded_budget_surface_and_detail_amount(self):
        # Specs: SPEC-0019, SPEC-0020, SPEC-0021 | CIDs: BUD-001, BUD-002, BUD-003
        # Render the local budget list and keep the seeded amount visible when the budget is opened.
        fixture = seed_fixture('budgeting')
        self.assertTrue(fixture, 'fixture must be available for this isolated scenario')
        assert_texts_present(self, self.driver, [
            'Budgeting', 'Budgets', 'Groceries Monthly', 'monthly', '300.00',
            'Travel Weekly', 'weekly', '75.00'
        ])
        self.assertTrue(tap_text(self.driver, 'Groceries Monthly'), 'seeded budget row should be tappable')
        assert_texts_present(self, self.driver, ['Groceries Monthly', '300.00', 'Food', 'Budget Book', 'All expenses'], timeout=4)
        self.assertTrue(
            replace_text_input_value(self.driver, '300.00', '350.00', 'budget amount'),
            'budget amount should be editable',
        )
        self.assertTrue(tap_text(self.driver, L['save']), 'budget detail should be saveable')
        assert_texts_present(self, self.driver, ['Groceries Monthly', '350.00'], timeout=4)
        restart_app(surface='budgets')
        assert_texts_present(self, self.driver, [
            'Groceries Monthly', 'monthly', '350.00',
            'Travel Weekly', 'weekly', '75.00',
        ], timeout=4)
        self.assertTrue(tap_text(self.driver, 'Groceries Monthly'),
                        'edited budget should remain reachable after relaunch')
        assert_texts_present(self, self.driver, [
            'Groceries Monthly', '350.00', 'Food', 'Budget Book', 'All expenses',
        ], timeout=4)

    def test_budgeting_list_groups_seeded_budget_from_local_state(self):
        fixture = seed_fixture('budgeting')
        self.assertTrue(fixture, 'fixture must be available for this isolated scenario')
        assert_texts_present(self, self.driver, [
            'Budgeting', 'Budgets', 'Groceries Monthly', 'monthly', '300.00',
            'Travel Weekly', 'weekly', '75.00'
        ])
        restart_app(surface='budgets')
        assert_texts_present(self, self.driver, [
            'Groceries Monthly', 'monthly', '300.00', 'Travel Weekly', 'weekly', '75.00'
        ])

    def test_budgeting_detail_keeps_filter_context_after_open(self):
        fixture = seed_fixture('budgeting')
        self.assertTrue(fixture, 'fixture must be available for this isolated scenario')
        self.assertTrue(tap_text(self.driver, 'Groceries Monthly'), 'seeded budget row should be tappable')
        assert_texts_present(self, self.driver, ['Groceries Monthly', '300.00', 'Food', 'Budget Book', 'All expenses'], timeout=4)
        restart_app(surface='budgets')
        self.assertTrue(tap_text(self.driver, 'Travel Weekly'), 'second seeded budget should be tappable')
        assert_texts_present(self, self.driver, [
            'Travel Weekly', '75.00', 'Transport', 'Travel Cash', 'Recent expenses'
        ], timeout=4)
        assert_no_external_surface(self)

    def test_planned_status_mutation_persists_with_template_context(self):
        # Specs: SPEC-0022, SPEC-0023 | CIDs: TPL-001, TPL-002
        # Render template and planner state from the local data model.
        fixture = seed_fixture('templates_planner')
        self.assertTrue(fixture, 'fixture must be available for this isolated scenario')
        assert_texts_present(self, self.driver, ['Templates', 'Monthly Rent', '-1200.00', 'Planner', 'Rent July', 'planned'])
        self.assertTrue(tap_changes_public_layout(self.driver, 'Rent July'), 'planned row should open its own context')
        assert_texts_present(self, self.driver, [
            'Planned transaction', 'Rent July', 'planned', 'Monthly Rent', 'Mark completed'
        ], timeout=4)
        self.assertTrue(tap_changes_public_layout(self.driver, 'Mark completed'),
                        'planned status should be mutable')
        assert_texts_present(self, self.driver, ['Rent July', 'completed'], timeout=4)
        self.assertFalse(wait_for_text(self.driver, 'planned', timeout=0.8),
                         'completed row retained the old planned status')
        restart_app(surface='templates')
        self.assertTrue(tap_text(self.driver, 'Rent July'), 'planned row should remain reachable')
        assert_texts_present(self, self.driver, [
            'Planned transaction', 'Rent July', 'completed', 'Monthly Rent',
        ], timeout=4)

    def test_templates_render_seeded_default_amount(self):
        fixture = seed_fixture('templates_planner')
        self.assertTrue(fixture, 'fixture must be available for this isolated scenario')
        assert_texts_present(self, self.driver, ['Templates', 'Monthly Rent', '-1200.00'])
        self.assertTrue(tap_changes_public_layout(self.driver, 'Monthly Rent'), 'template row should open its own context')
        assert_texts_present(self, self.driver, [
            'Template detail', 'Monthly Rent', '-1200.00', 'Default action', 'Create transaction', L['save']
        ], timeout=4)
        self.assertTrue(
            replace_text_input_value(self.driver, '-1200.00', '-1250.00', 'template amount'),
            'template default amount should be editable',
        )
        self.assertTrue(tap_text(self.driver, L['save']), 'template should be saveable')
        assert_texts_present(self, self.driver, ['Monthly Rent', '-1250.00'], timeout=4)
        restart_app(surface='templates')
        assert_texts_present(self, self.driver, ['Monthly Rent', '-1250.00'])
        self.assertTrue(tap_changes_public_layout(self.driver, 'Monthly Rent'),
                        'persisted template should reopen after relaunch')
        assert_texts_present(self, self.driver, [
            'Template detail', 'Monthly Rent', '-1250.00',
            'Default action', 'Create transaction',
        ], timeout=4)

    def test_planner_render_and_open_keeps_planned_context(self):
        fixture = seed_fixture('templates_planner')
        self.assertTrue(fixture, 'fixture must be available for this isolated scenario')
        assert_texts_present(self, self.driver, ['Planner', 'Rent July', 'planned'])
        self.assertTrue(tap_changes_public_layout(self.driver, 'Rent July'), 'planned row should open its own context')
        assert_texts_present(self, self.driver, [
            'Planned transaction', 'Rent July', 'Status', 'planned', 'Monthly Rent'
        ], timeout=4)

    def test_reports_recalculate_derives_seeded_expense_groups(self):
        fixture = seed_fixture('reports_seed')
        self.assertTrue(fixture, 'fixture must be available for this isolated scenario')
        self.assertFalse(wait_for_text(self.driver, 'Food -12.50', timeout=0.8),
                         'public shell must not precompute report output')
        self.assertTrue(tap_text(self.driver, 'Recalculate'), 'report recalculation should be user-triggered')
        assert_texts_present(self, self.driver, ['Reports', 'Distribution', 'Food -12.50', 'Transport -20.00'])
        restart_app(surface='reports')
        self.assertTrue(tap_text(self.driver, 'Recalculate'))
        assert_texts_present(self, self.driver, ['Distribution', 'Food -12.50', 'Transport -20.00'])

    def test_reports_history_keeps_income_and_navigation_context(self):
        fixture = seed_fixture('reports_seed')
        self.assertTrue(fixture, 'fixture must be available for this isolated scenario')
        self.assertTrue(tap_text(self.driver, 'Recalculate'))
        assert_texts_present(self, self.driver, ['History', 'Distribution', 'Food -12.50'])
        self.assertTrue(tap_changes_public_layout(self.driver, 'History'), 'History should open a distinct report surface')
        assert_texts_present(self, self.driver, ['History', 'Salary 1000.00', 'July 2026'], timeout=4)
        self.assertTrue(tap_text(self.driver, 'Previous period'), 'previous-period control should be tappable')
        self.assertTrue(wait_for_text(self.driver, 'June 2026', timeout=4), 'previous period should update report context')
        self.assertTrue(tap_text(self.driver, 'Next period'), 'next-period control should be tappable')
        assert_texts_present(self, self.driver, ['July 2026', 'Salary 1000.00'], timeout=4)

    def test_reports_recalculate_replaces_stale_rows_for_new_inputs(self):
        self.assertTrue(seed_fixture('reports_seed'))
        self.assertFalse(wait_for_text(self.driver, 'Food -12.50', timeout=0.8),
                         'derived July row existed before Recalculate')
        self.assertTrue(tap_text(self.driver, 'Recalculate'))
        assert_texts_present(
            self, self.driver, ['Food -12.50', 'Transport -20.00'], timeout=2,
        )

        self.assertTrue(seed_fixture('reports_variant'))
        self.assertFalse(wait_for_text(self.driver, 'Food -7.25', timeout=0.8),
                         'derived August row existed before Recalculate')
        self.assertTrue(tap_text(self.driver, 'Recalculate'))
        assert_texts_present(
            self, self.driver, ['Food -7.25', 'Transport -31.00'], timeout=2,
        )
        for stale_row in ('Food -12.50', 'Transport -20.00'):
            self.assertFalse(wait_for_text(self.driver, stale_row, timeout=0.8),
                             f'report must not retain a total from the previous fixture: {stale_row}')
