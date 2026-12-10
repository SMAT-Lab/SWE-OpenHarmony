# -*- coding: utf-8 -*-
"""Filter and sort tests for Loop Habit Tracker.

Covers: hide archived/completed, sort by name/color/score/status/manually, drag reorder.
Suite: spec_filter_sort_test
Specs: SPEC-034 through SPEC-042
"""
import unittest

try:
    from hypium import BY
except ImportError:
    BY = None

from .helpers import (
    get_driver, release_driver, wait_for_text, exists_safe,
    tap_text, tap_id, StateGuard, wait_for_absent, assert_text_above,
    long_click_text, restart_app, wait_for_any,
    visible_text_order, input_text, tap_number_cell_for_habit,
    component_text_by_id,
    drag_between_texts, confirm_archive_dialog,
)
from .labels import L


def open_filter_menu(driver):
    """Open the filter/sort menu on the main list."""
    # The filter icon is in the toolbar; tap the filter image or find filter menu
    # Try tapping the filter icon (second image in toolbar after FAB)
    if not exists_safe(driver, BY.text('Show archived')):
        # Need to open filter menu - tap the filter icon
        tap_id(driver, 'actionFilter')
    wait_for_text(driver, 'Show archived', timeout=3)


def close_filter_menu(driver):
    """Close the inline filter panel without navigating away from the list."""
    if exists_safe(driver, BY.text('Show archived')):
        if not tap_id(driver, 'actionFilter'):
            return False
    return wait_for_absent(driver, 'Show archived', timeout=3)


class TestFilterSort(unittest.TestCase):
    """Filter and sort tests: verify list content and order changes."""

    @classmethod
    def setUpClass(cls):
        cls.driver = get_driver()

    @classmethod
    def tearDownClass(cls):
        release_driver()

    def _apply_sort_and_assert(self, action_id, action_label, expected_order):
        names = ['Exercise', 'Read', 'Walk', 'Meditate', 'Sleep']
        before = visible_text_order(self.driver, names)
        self.assertEqual(before, names, 'fresh-install habit order does not match the public fixture')
        open_filter_menu(self.driver)
        self.assertTrue(tap_id(self.driver, action_id) or tap_text(self.driver, action_label))
        self.assertTrue(close_filter_menu(self.driver), 'Filter panel should close without leaving the list')
        import time
        time.sleep(0.5)
        after = visible_text_order(self.driver, names)
        self.assertCountEqual(after, before, 'sorting lost or duplicated a habit')
        self.assertEqual(
            after, expected_order,
            '%s did not order habits by the public fixture field values' % action_label,
        )
        restart_app()
        self.assertEqual(
            visible_text_order(self.driver, names), after,
            '%s order did not persist after relaunch' % action_label,
        )

    # ── SPEC-034: Toggle hide archived ─────────────────────────────────

    def test_toggle_hide_archived(self):
        """SPEC-034: Hide archived filter hides archived habits and persists pref."""
        driver = self.driver
        guard = StateGuard(
            baseline_id='seeded_habits',
            allowed_mutations={'db_habits', 'prefs'},
            must_restore=True
        )
        guard.load_baseline_state(driver)
        self.addCleanup(guard.restore_baseline_state, driver)
        self.assertTrue(wait_for_text(driver, 'Exercise', timeout=10))
        self.assertTrue(long_click_text(driver, 'Exercise'), 'Exercise should enter selection mode')
        self.assertTrue(tap_text(driver, L['archive']))
        self.assertTrue(confirm_archive_dialog(driver),
                        'Archive confirmation should expose Yes/No and accept Yes')
        self.assertTrue(wait_for_any(driver, (L['habit_archived'], L['habits_archived']), timeout=5))
        open_filter_menu(driver)
        self.assertTrue(
            tap_id(driver, 'actionHideArchived') or tap_text(driver, L['hide_archived']),
            'Show archived control should be tappable'
        )
        self.assertTrue(
            wait_for_text(driver, 'Exercise', timeout=5),
            'Enabling Show archived should reveal the archived habit'
        )
        restart_app()
        self.assertTrue(wait_for_text(driver, 'Exercise', timeout=5),
                        'Show archived preference did not persist across relaunch')
        open_filter_menu(driver)
        self.assertTrue(
            tap_id(driver, 'actionHideArchived') or tap_text(driver, L['hide_archived']),
            'Show archived control should be tappable'
        )
        self.assertTrue(
            wait_for_absent(driver, 'Exercise', timeout=4),
            'Archived habit should be hidden when filter is checked'
        )
        restart_app()
        self.assertTrue(wait_for_absent(driver, 'Exercise', timeout=4),
                        'hidden-archived preference did not persist across relaunch')

    # ── SPEC-035: Toggle show archived ──────────────────────────────────

    def test_show_archived(self):
        """SPEC-035: Unchecking hide archived shows archived habits again."""
        driver = self.driver
        guard = StateGuard(
            baseline_id='seeded_habits',
            allowed_mutations={'db_habits', 'prefs'},
            must_restore=True
        )
        guard.load_baseline_state(driver)
        self.addCleanup(guard.restore_baseline_state, driver)
        self.assertTrue(wait_for_text(driver, 'Exercise', timeout=10))
        long_click_text(driver, 'Exercise')
        self.assertTrue(tap_text(driver, L['archive']))
        self.assertTrue(wait_for_any(driver, (L['habit_archived'], L['habits_archived']), timeout=5))
        self.assertTrue(wait_for_absent(driver, 'Exercise', timeout=4))
        open_filter_menu(driver)
        self.assertTrue(tap_id(driver, 'actionHideArchived'))
        self.assertTrue(
            wait_for_text(driver, 'Exercise', timeout=5),
            'Archived habit should be visible again after unchecking filter'
        )
        long_click_text(driver, 'Exercise')
        self.assertTrue(tap_text(driver, L['unarchive']))
        self.assertTrue(wait_for_any(driver, (L['habit_unarchived'], L['habits_unarchived']), timeout=5))
        open_filter_menu(driver)
        self.assertTrue(tap_id(driver, 'actionHideArchived'))

    # ── SPEC-036: Toggle hide completed ────────────────────────────────

    def test_toggle_hide_completed(self):
        """SPEC-036: Hide completed filter hides completed habits."""
        driver = self.driver
        guard = StateGuard(
            baseline_id='seeded_habits',
            allowed_mutations={'db_repetitions', 'prefs'},
            must_restore=True
        )
        guard.load_baseline_state(driver)
        self.addCleanup(guard.restore_baseline_state, driver)

        for habit_id, habit_name in ((2, 'Read'), (4, 'Meditate')):
            self.assertTrue(tap_id(driver, f'checkmark_{habit_id}_0'), f'{habit_name} today cell should be tappable')
            self.assertTrue(wait_for_text(driver, 'YES', timeout=3), f'{habit_name} entry dialog should open')
            self.assertTrue(tap_text(driver, 'YES'), f'{habit_name} should accept a completed entry')
            self.assertTrue(wait_for_text(driver, habit_name, timeout=5))

        self.assertTrue(tap_number_cell_for_habit(driver, 'Sleep'), 'Sleep today cell should be tappable')
        self.assertTrue(wait_for_text(driver, 'Save', timeout=3), 'Sleep numerical entry dialog should open')
        self.assertTrue(tap_id(driver, 'valueInput'))
        self.assertTrue(input_text(driver, 'valueInput', '7'), 'Sleep value should be editable')
        self.assertEqual(component_text_by_id('valueInput'), '7',
                         'Sleep input should expose the live value before commit')
        self.assertTrue(tap_text(driver, 'Save'))
        self.assertTrue(wait_for_text(driver, 'Sleep', timeout=5))

        open_filter_menu(driver)
        self.assertTrue(tap_id(driver, 'actionHideCompleted') or tap_text(driver, L['hide_completed']))
        for habit in ('Exercise', 'Read', 'Walk', 'Meditate', 'Sleep'):
            self.assertTrue(wait_for_absent(driver, habit, timeout=5), f'Completed habit remained visible: {habit}')
        self.assertTrue(
            wait_for_text(driver, L['no_habits_left'], timeout=5),
            'Hiding an entirely completed fixture should show the public empty state'
        )
        restart_app()
        self.assertTrue(wait_for_text(driver, L['no_habits_left'], timeout=5),
                        'Completed filter or entries did not persist across relaunch')
        for habit in ('Exercise', 'Read', 'Walk', 'Meditate', 'Sleep'):
            self.assertTrue(wait_for_absent(driver, habit, timeout=3), f'Filtered habit reappeared after relaunch: {habit}')

    # ── SPEC-037: Sort by name ─────────────────────────────────────────

    def test_sort_by_name(self):
        """SPEC-037: Sort by name toggles ascending/descending."""
        driver = self.driver
        guard = StateGuard(
            baseline_id='seeded_habits',
            allowed_mutations={'prefs'},
            must_restore=True
        )
        guard.load_baseline_state(driver)
        self.assertTrue(wait_for_text(driver, 'Exercise', timeout=10))
        open_filter_menu(driver)
        self.assertTrue(tap_id(driver, 'actionSortName') or tap_text(driver, L['sort_by_name']))
        self.assertTrue(close_filter_menu(driver), 'Filter panel should close without leaving the list')
        import time
        time.sleep(0.5)
        expected = ['Exercise', 'Meditate', 'Read', 'Sleep', 'Walk']
        self.assertEqual(visible_text_order(driver, expected), expected,
                         'name sort did not produce the complete alphabetical order')
        restart_app()
        self.assertEqual(visible_text_order(driver, expected), expected,
                         'name sort did not persist after relaunch')
        guard.restore_baseline_state(driver)

    # ── SPEC-038: Sort by color ────────────────────────────────────────

    def test_sort_by_color(self):
        """SPEC-038: Sort by color toggles ascending/descending."""
        driver = self.driver
        guard = StateGuard(
            baseline_id='seeded_habits',
            allowed_mutations={'prefs'},
            must_restore=True
        )
        guard.load_baseline_state(driver)
        self._apply_sort_and_assert(
            'actionSortColor', L['sort_by_color'],
            ['Sleep', 'Read', 'Exercise', 'Walk', 'Meditate']
        )
        guard.restore_baseline_state(driver)

    # ── SPEC-039: Sort by score ────────────────────────────────────────

    def test_sort_by_score(self):
        """SPEC-039: Sort by score defaults to descending, toggles to ascending."""
        driver = self.driver
        guard = StateGuard(
            baseline_id='seeded_habits',
            allowed_mutations={'prefs'},
            must_restore=True
        )
        guard.load_baseline_state(driver)
        self._apply_sort_and_assert(
            'actionSortScore', L['sort_by_score'],
            ['Exercise', 'Sleep', 'Walk', 'Read', 'Meditate']
        )
        guard.restore_baseline_state(driver)

    # ── SPEC-040: Sort by status ───────────────────────────────────────

    def test_sort_by_status(self):
        """SPEC-040: Sort by status toggles ascending/descending."""
        driver = self.driver
        guard = StateGuard(
            baseline_id='seeded_habits',
            allowed_mutations={'prefs'},
            must_restore=True
        )
        guard.load_baseline_state(driver)
        self._apply_sort_and_assert(
            'actionSortStatus', L['sort_by_status'],
            ['Exercise', 'Walk', 'Read', 'Meditate', 'Sleep']
        )
        guard.restore_baseline_state(driver)

    # ── SPEC-041: Sort manually ────────────────────────────────────────

    def test_sort_manually(self):
        """SPEC-041: Sort manually orders by position with up-arrow icon."""
        driver = self.driver
        guard = StateGuard(
            baseline_id='seeded_habits',
            allowed_mutations={'prefs'},
            must_restore=True
        )
        guard.load_baseline_state(driver)
        self.assertTrue(wait_for_text(driver, 'Exercise', timeout=10))
        open_filter_menu(driver)
        self.assertTrue(tap_id(driver, 'actionSortName') or tap_text(driver, L['sort_by_name']))
        self.assertTrue(close_filter_menu(driver), 'Filter panel should close without leaving the list')
        assert_text_above(self, driver, 'Meditate', 'Read')
        open_filter_menu(driver)
        self.assertTrue(tap_id(driver, 'actionSortManual') or tap_text(driver, L['sort_manually']))
        self.assertTrue(close_filter_menu(driver), 'Filter panel should close without leaving the list')
        import time
        time.sleep(0.5)
        expected = ['Exercise', 'Read', 'Walk', 'Meditate', 'Sleep']
        self.assertEqual(visible_text_order(driver, expected), expected,
                         'manual sort did not restore stored positions')
        restart_app()
        self.assertEqual(visible_text_order(driver, expected), expected,
                         'manual sort preference did not persist after relaunch')
        guard.restore_baseline_state(driver)

    # ── SPEC-042: Drag to reorder ──────────────────────────────────────

    def test_drag_reorder(self):
        """SPEC-042: Dragging a habit card updates its position."""
        driver = self.driver
        guard = StateGuard(
            baseline_id='seeded_habits',
            allowed_mutations={'db_habits'},
            must_restore=True
        )
        guard.load_baseline_state(driver)
        names = ['Exercise', 'Read', 'Walk', 'Meditate', 'Sleep']
        before = visible_text_order(driver, names)
        self.assertTrue(
            drag_between_texts(driver, 'Exercise', 'Walk'),
            'Exercise and Walk drag endpoints should be visible',
        )
        after = visible_text_order(driver, names)
        self.assertCountEqual(after, before, 'drag reorder lost or duplicated a habit')
        self.assertNotEqual(after, before, 'drag reorder did not change visible order')
        restart_app()
        self.assertEqual(visible_text_order(driver, names), after,
                         'manual drag order did not persist after relaunch')
        guard.restore_baseline_state(driver)
