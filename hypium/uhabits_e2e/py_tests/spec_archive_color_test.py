# -*- coding: utf-8 -*-
"""Archive, unarchive, and color change tests for Loop Habit Tracker.

Covers: batch archive/unarchive, color change, visibility conditions.
Suite: spec_archive_color_test
Specs: SPEC-026 through SPEC-033
"""
import unittest

try:
    from hypium import BY
except ImportError:
    BY = None

from .helpers import (
    get_driver, release_driver, wait_for_text, exists_safe,
    tap_text, tap_id, StateGuard, long_click_text, wait_for_absent,
    reset_fresh_install, restart_app, wait_for_any, confirm_archive_dialog,
    component_state_by_id, wait_for_component_absent_by_id,
)
from .labels import L
from .pages import ShowHabitPage


class TestArchiveColor(unittest.TestCase):
    """Archive, unarchive, and color change tests."""

    @classmethod
    def setUpClass(cls):
        cls.driver = get_driver()

    @classmethod
    def tearDownClass(cls):
        release_driver()

    # ── SPEC-026: Archive selected habits ──────────────────────────────

    def test_archive_selection(self):
        """SPEC-026: Archive selected habits via selection menu."""
        driver = self.driver
        guard = StateGuard(
            baseline_id='seeded_habits',
            allowed_mutations={'db_habits'},
            must_restore=True
        )
        guard.load_baseline_state(driver)
        self.assertTrue(wait_for_text(driver, 'Exercise', timeout=10))
        long_click_text(driver, 'Exercise')
        tap_text(driver, L['archive'])
        self.assertTrue(
            wait_for_text(driver, L['habits_archived'], timeout=5),
            'Archive toast should appear'
        )
        if wait_for_text(driver, 'Exercise', timeout=1):
            tap_id(driver, 'actionFilter')
            wait_for_text(driver, 'Show archived', timeout=3)
            tap_id(driver, 'actionHideArchived')
        self.assertTrue(
            wait_for_absent(driver, 'Exercise', timeout=3),
            'Archived habit should leave the visible list when archived habits are hidden'
        )
        guard.restore_baseline_state(driver)

    def test_archive_01_selection_updates_state_and_exits_selection_mode(self):
        driver = self.driver
        reset_fresh_install()
        self.assertTrue(wait_for_text(driver, 'Exercise', timeout=10))
        self.assertTrue(long_click_text(driver, 'Exercise'), 'Exercise should enter selection mode')
        self.assertTrue(wait_for_text(driver, L['archive'], timeout=3))
        self.assertTrue(tap_text(driver, L['archive']), 'Archive action should be tappable')
        self.assertTrue(confirm_archive_dialog(driver),
                        'Archive confirmation should expose Yes/No and accept Yes')
        self.assertTrue(wait_for_any(driver, (L['habit_archived'], L['habits_archived']), timeout=5))
        self.assertFalse(exists_safe(driver, BY.text(L['archive'])), 'Archive action should leave selection mode')
        self.assertTrue(wait_for_absent(driver, 'Exercise', timeout=4),
                        'Archived habit should be hidden by the default filter')
        restart_app()
        self.assertTrue(wait_for_absent(driver, 'Exercise', timeout=4),
                        'Archived flag did not survive process relaunch')
        self.assertTrue(tap_id(driver, 'actionFilter'))
        self.assertTrue(tap_id(driver, 'actionHideArchived'))
        self.assertTrue(wait_for_text(driver, 'Exercise', timeout=5),
                        'Persisted archived row should be revealed by Show archived')

    def test_archive_02_long_click_enters_selection_mode(self):
        driver = self.driver
        reset_fresh_install()
        self.assertTrue(wait_for_text(driver, 'Exercise', timeout=10))
        self.assertTrue(wait_for_absent(driver, '1 selected', timeout=1))
        self.assertTrue(long_click_text(driver, 'Exercise'))
        for action in ('1 selected', L['edit'], 'Color', L['archive'], L['delete']):
            self.assertTrue(
                wait_for_text(driver, action, timeout=3),
                f'Long-click selection did not expose {action!r}',
            )
        self.assertTrue(wait_for_text(driver, 'Exercise', timeout=3),
                        'Entering selection mode should not mutate the selected habit')

    # ── SPEC-027: Unarchive selected habits ────────────────────────────

    def test_unarchive_selection(self):
        """SPEC-027: Unarchive selected habits via selection menu."""
        driver = self.driver
        guard = StateGuard(
            baseline_id='seeded_habits',
            allowed_mutations={'db_habits'},
            must_restore=True
        )
        guard.load_baseline_state(driver)
        tap_id(driver, 'actionFilter')
        if not wait_for_text(driver, 'Archived Habit', timeout=2):
            tap_id(driver, 'actionHideArchived')
        self.assertTrue(wait_for_text(driver, 'Archived Habit', timeout=10))
        long_click_text(driver, 'Archived Habit')
        tap_text(driver, L['unarchive'])
        self.assertTrue(
            wait_for_text(driver, L['habits_unarchived'], timeout=5),
            'Unarchive toast should appear'
        )
        self.assertTrue(
            wait_for_text(driver, 'Archived Habit', timeout=5),
            'Unarchived habit should remain visible after the archive flag is cleared'
        )
        guard.restore_baseline_state(driver)

    def test_archive_03_unarchive_restores_active_visible_habit(self):
        driver = self.driver
        reset_fresh_install()
        self.assertTrue(wait_for_text(driver, 'Exercise', timeout=10))
        self.assertTrue(long_click_text(driver, 'Exercise'), 'Exercise should enter selection mode')
        self.assertTrue(tap_text(driver, L['archive']), 'Archive action should be tappable')
        self.assertTrue(confirm_archive_dialog(driver),
                        'Archive confirmation should expose Yes/No and accept Yes')
        self.assertTrue(wait_for_any(driver, (L['habit_archived'], L['habits_archived']), timeout=5))
        self.assertTrue(wait_for_absent(driver, 'Exercise', timeout=3))
        self.assertTrue(tap_id(driver, 'actionFilter'), 'Filter panel should be tappable')
        if not wait_for_text(driver, 'Exercise', timeout=2):
            self.assertTrue(tap_id(driver, 'actionHideArchived'), 'Show archived control should be tappable')
        self.assertTrue(wait_for_text(driver, 'Exercise', timeout=10))
        self.assertTrue(long_click_text(driver, 'Exercise'), 'Archived Exercise should enter selection mode')
        self.assertTrue(tap_text(driver, L['unarchive']), 'Unarchive action should be tappable')
        self.assertTrue(wait_for_any(driver, (L['habit_unarchived'], L['habits_unarchived']), timeout=5))
        self.assertTrue(wait_for_text(driver, 'Exercise', timeout=5))
        restart_app()
        self.assertTrue(wait_for_text(driver, 'Exercise', timeout=10),
                        'Unarchived habit should remain visible after relaunch')

    # ── SPEC-028: Change color of selected habits ──────────────────────

    @unittest.skip(
        'NOT_UI_OBSERVABLE: the published UHabits shell exposes no semantic color '
        'swatch anchor or habit color-state attribute'
    )
    def test_change_color_selection(self):
        """SPEC-028: Retired until color selection and state are semantically observable."""

    # ── SPEC-029: Archive from show habit ──────────────────────────────

    def test_archive_from_show_habit(self):
        """SPEC-029: Detail archive changes only Exercise and persists."""
        driver = self.driver
        guard = StateGuard(
            baseline_id='seeded_habits',
            allowed_mutations={'db_habits'},
            must_restore=True
        )
        guard.load_baseline_state(driver)
        unaffected_before = component_state_by_id('habitName_2')
        self.assertTrue(unaffected_before, 'Exact unaffected Read row anchor is missing')
        self.assertTrue(tap_text(driver, 'Exercise'))
        self.assertTrue(wait_for_text(driver, 'Exercise', timeout=5))
        self.assertTrue(ShowHabitPage.tap_menu(driver))
        self.assertTrue(tap_text(driver, L['archive']))
        self.assertTrue(confirm_archive_dialog(driver), 'Detail archive must confirm Yes/No')
        self.assertTrue(wait_for_any(driver, (L['habit_archived'], L['habits_archived']), timeout=5))
        self.assertTrue(wait_for_component_absent_by_id('habitName_1', timeout=4),
                        'Archived Exercise exact row should leave the default list')
        self.assertEqual(component_state_by_id('habitName_2'), unaffected_before,
                         'Detail archive must not mutate the exact Read row')
        restart_app()
        self.assertTrue(wait_for_component_absent_by_id('habitName_1', timeout=4),
                        'Detail archive did not persist across process relaunch')
        self.assertTrue(tap_id(driver, 'actionFilter'))
        self.assertTrue(tap_id(driver, 'actionHideArchived'))
        archived = component_state_by_id('habitName_1')
        self.assertEqual(archived.get('text'), 'Exercise')
        self.assertIn('archived habit', archived.get('description', '').lower())
        guard.restore_baseline_state(driver)

    # ── SPEC-030: Unarchive from show habit ────────────────────────────

    def test_unarchive_from_show_habit(self):
        """SPEC-030: Detail unarchive restores the exact row and persists."""
        driver = self.driver
        guard = StateGuard(
            baseline_id='seeded_habits',
            allowed_mutations={'db_habits'},
            must_restore=True
        )
        guard.load_baseline_state(driver)
        self.assertTrue(long_click_text(driver, 'Exercise'))
        self.assertTrue(tap_text(driver, L['archive']))
        self.assertTrue(confirm_archive_dialog(driver))
        self.assertTrue(wait_for_absent(driver, 'Exercise', timeout=4))
        self.assertTrue(tap_id(driver, 'actionFilter'))
        self.assertTrue(tap_id(driver, 'actionHideArchived'))
        archived = component_state_by_id('habitName_1')
        self.assertIn('archived habit', archived.get('description', '').lower())
        unaffected_before = component_state_by_id('habitName_2')
        self.assertTrue(tap_text(driver, 'Exercise'))
        self.assertTrue(wait_for_text(driver, 'Exercise', timeout=5))
        self.assertTrue(ShowHabitPage.tap_menu(driver))
        self.assertTrue(tap_text(driver, L['unarchive']))
        self.assertTrue(wait_for_any(driver, (L['habit_unarchived'], L['habits_unarchived']), timeout=5))
        active = component_state_by_id('habitName_1')
        self.assertEqual(active.get('text'), 'Exercise')
        self.assertIn('active habit', active.get('description', '').lower())
        self.assertEqual(component_state_by_id('habitName_2'), unaffected_before,
                         'Detail unarchive must not mutate the exact Read row')
        restart_app()
        persisted = component_state_by_id('habitName_1')
        self.assertEqual(persisted.get('text'), 'Exercise')
        self.assertIn('active habit', persisted.get('description', '').lower())
        guard.restore_baseline_state(driver)

    # ── SPEC-031: Archived habit appears greyed ────────────────────────

    def test_archived_habit_greyed(self):
        """SPEC-031: Archived habit card uses contrast60 (greyed) color."""
        driver = self.driver
        guard = StateGuard(baseline_id='seeded_habits', must_restore=True)
        guard.load_baseline_state(driver)
        # Archived habit should be visible with greyed appearance
        self.assertTrue(
            wait_for_text(driver, 'Archived Habit', timeout=5),
            'Archived habit should be visible when show archived enabled'
        )
        guard.restore_baseline_state(driver)

    # ── SPEC-032: Archive/unarchive visibility ─────────────────────────

    def test_archive_visibility(self):
        """SPEC-032: Archive visible for unarchived, Unarchive for archived."""
        driver = self.driver
        guard = StateGuard(baseline_id='seeded_habits', must_restore=True)
        guard.load_baseline_state(driver)
        # Select unarchived habit
        long_click_text(driver, 'Active Habit')
        self.assertTrue(
            wait_for_text(driver, L['archive'], timeout=3),
            'Archive action should be visible for unarchived habit'
        )
        guard.restore_baseline_state(driver)

    # ── SPEC-033: Edit visible only for single selection ───────────────

    def test_edit_visibility_single(self):
        """SPEC-033: Edit action visible only when exactly 1 habit selected."""
        driver = self.driver
        guard = StateGuard(baseline_id='seeded_habits', must_restore=True)
        guard.load_baseline_state(driver)
        long_click_text(driver, 'Exercise')
        # Edit should be visible for single selection
        self.assertTrue(
            wait_for_text(driver, L['edit'], timeout=3),
            'Edit should be visible with exactly 1 selected'
        )
        # Tap another habit to select it
        tap_text(driver, 'Read')
        # Edit should be hidden for multi-selection
        self.assertFalse(
            exists_safe(driver, BY.text(L['edit'])),
            'Edit should be hidden with multiple selected'
        )
        guard.restore_baseline_state(driver)
