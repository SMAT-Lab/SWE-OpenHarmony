# -*- coding: utf-8 -*-
"""Habit CRUD tests for Loop Habit Tracker.

Covers: create, edit, delete habits, validation, dialog dismiss, back.
Suite: spec_habit_crud_test
Specs: SPEC-001 through SPEC-011
"""
import unittest
import time

try:
    from hypium import BY
except ImportError:
    BY = None

from .helpers import (
    get_driver, release_driver, wait_for_text, exists_safe,
    tap_text, tap_id, restart_app, StateGuard, long_click_text,
    safe_press_back, scroll_to_id, scroll_and_tap_id, scroll_and_input_id,
    input_text, wait_for_absent, visible_habit_rows
)
from .labels import L
from .pages import MainPage, EditHabitPage


class TestHabitCRUD(unittest.TestCase):
    """Habit CRUD tests: create, edit, delete, validation."""

    @classmethod
    def setUpClass(cls):
        cls.driver = get_driver()

    @classmethod
    def tearDownClass(cls):
        release_driver()

    def setUp(self):
        self.guard = StateGuard(
            baseline_id='seeded_habits',
            allowed_mutations={'db_habits', 'prefs'},
            must_restore=True
        )
        self.guard.load_baseline_state(self.driver)

    def tearDown(self):
        if self.guard.must_restore:
            self.guard.restore_baseline_state(self.driver)

    # ── SPEC-001: Create yes-no habit ──────────────────────────────────

    def test_create_yesno_habit(self):
        """SPEC-001: Create yes-no habit via FAB, type dialog, and Save."""
        driver = self.driver
        baseline_rows = visible_habit_rows()
        EditHabitPage.open_create(driver, habit_type='yes_no')
        EditHabitPage.save(driver)
        self.assertTrue(wait_for_text(driver, L['cannot_be_blank'], timeout=5),
                        'Empty name should be rejected on the same form')
        self.assertTrue(exists_safe(driver, BY.id('nameInput')),
                        'Empty-name validation must not close the form')
        self.assertTrue(safe_press_back(driver))
        if not exists_safe(driver, BY.id('actionCreateHabit')):
            self.assertTrue(safe_press_back(driver))
        self.assertEqual(visible_habit_rows(), baseline_rows,
                         'Empty-name rejection inserted or removed a habit row')

        EditHabitPage.open_create(driver, habit_type='yes_no')
        EditHabitPage.set_name(driver, 'Morning Run')
        EditHabitPage.save(driver)
        self.assertTrue(
            wait_for_text(driver, L['habit_created'], timeout=5),
            'Habit created toast should appear'
        )
        self.assertTrue(
            wait_for_text(driver, 'Morning Run', timeout=5),
            'New habit should appear in list'
        )
        self.assertTrue(wait_for_text(driver, 'Exercise', timeout=3),
                        'Creating a habit must not replace the public fixture')
        created_rows = visible_habit_rows()
        new_ids = set(created_rows) - set(baseline_rows)
        self.assertEqual(len(new_ids), 1,
                         'Valid save must add exactly one new yes/no habit identity')
        self.assertEqual([created_rows[row_id] for row_id in new_ids], ['Morning Run'],
                         'The one new yes/no identity must belong to Morning Run')
        self.assertEqual(list(created_rows.values()).count('Morning Run'), 1,
                         'Valid save inserted duplicate Morning Run rows')
        restart_app()
        self.assertTrue(wait_for_text(driver, 'Morning Run', timeout=5),
                        'Created yes/no habit did not persist after relaunch')
        self.assertTrue(wait_for_text(driver, 'Exercise', timeout=3),
                        'Created habit corrupted an unrelated fixture row')
        self.assertEqual(list(visible_habit_rows().values()).count('Morning Run'), 1,
                         'Created yes/no habit did not remain a unique persisted row')

    # ── SPEC-002: Create numerical habit ───────────────────────────────

    def test_create_numerical_habit(self):
        """SPEC-002: Create numerical habit with target and unit."""
        driver = self.driver
        baseline_rows = visible_habit_rows()
        EditHabitPage.open_create(driver, habit_type='measurable')
        EditHabitPage.set_name(driver, 'Steps')
        EditHabitPage.save(driver)
        self.assertTrue(scroll_to_id(driver, 'targetInput', max_swipes=3))
        self.assertTrue(wait_for_text(driver, L['cannot_be_blank'], timeout=5),
                        'Empty numerical target should be rejected')
        self.assertTrue(safe_press_back(driver))
        if not exists_safe(driver, BY.id('actionCreateHabit')):
            self.assertTrue(safe_press_back(driver))
        self.assertEqual(visible_habit_rows(), baseline_rows,
                         'Empty-target rejection inserted or removed a habit row')

        EditHabitPage.open_create(driver, habit_type='measurable')
        EditHabitPage.set_name(driver, 'Steps')
        self.assertTrue(scroll_and_input_id(driver, 'targetInput', '10000', max_swipes=8))
        self.assertTrue(scroll_and_input_id(driver, 'unitInput', 'steps', max_swipes=8))
        EditHabitPage.save(driver)
        self.assertTrue(
            wait_for_text(driver, L['habit_created'], timeout=5),
            'Habit created toast should appear'
        )
        self.assertTrue(
            wait_for_text(driver, 'Steps', timeout=5),
            'New numerical habit should appear in list'
        )
        created_rows = visible_habit_rows()
        new_ids = set(created_rows) - set(baseline_rows)
        self.assertEqual(len(new_ids), 1,
                         'Valid numerical save must add exactly one new habit identity')
        self.assertEqual([created_rows[row_id] for row_id in new_ids], ['Steps'],
                         'The one new numerical identity must belong to Steps')
        self.assertEqual(list(created_rows.values()).count('Steps'), 1,
                         'Valid numerical save inserted duplicate Steps rows')
        self.assertTrue(tap_text(driver, 'Steps'), 'New numerical habit should open from the list')
        self.assertTrue(
            wait_for_text(driver, 'Today: 0 / 10000 steps', timeout=5),
            'New numerical habit should render the saved target and unit on detail'
        )
        restart_app()
        self.assertEqual(list(visible_habit_rows().values()).count('Steps'), 1,
                         'Created numerical habit did not remain a unique persisted row')
        self.assertTrue(tap_text(driver, 'Steps'),
                        'Persisted numerical habit should reopen after relaunch')
        self.assertTrue(wait_for_text(driver, 'Today: 0 / 10000 steps', timeout=5),
                        'Numerical target/unit did not persist after relaunch')

    # ── SPEC-003: Edit existing habit name ─────────────────────────────

    def test_edit_habit_name(self):
        """SPEC-003: Edit existing habit name via selection + Edit."""
        driver = self.driver
        self.assertTrue(
            wait_for_text(driver, 'Exercise', timeout=10),
            'Exercise habit should be visible after seeding DS-02'
        )
        self.assertTrue(long_click_text(driver, 'Exercise'), 'Exercise should enter selection mode')
        self.assertTrue(tap_text(driver, L['edit']))
        self.assertTrue(wait_for_text(driver, L['edit_habit'], timeout=5))
        self.assertTrue(tap_id(driver, 'nameInput'))
        self.assertTrue(input_text(driver, 'nameInput', ''))
        self.assertTrue(input_text(driver, 'nameInput', 'Should Not Save'))
        self.assertTrue(safe_press_back(driver))
        if wait_for_text(driver, L['edit_habit'], timeout=1):
            self.assertTrue(safe_press_back(driver))
        restart_app()
        self.assertTrue(wait_for_text(driver, 'Exercise', timeout=5),
                        'Cancelling edit changed the persisted habit')
        self.assertTrue(wait_for_absent(driver, 'Should Not Save', timeout=2),
                        'Unsaved edit leaked into the habit list')

        self.assertTrue(long_click_text(driver, 'Exercise'), 'Exercise should enter selection mode')
        time.sleep(0.5)
        self.assertTrue(tap_text(driver, L['edit']), 'Edit action should be tappable')
        wait_for_text(driver, L['edit_habit'], timeout=5)
        # Wait for the edit form to load existing data
        time.sleep(1.5)
        self.assertTrue(tap_id(driver, 'nameInput'), 'Name input should be tappable')
        self.assertTrue(input_text(driver, 'nameInput', ''), 'Name input should be clearable')
        self.assertTrue(input_text(driver, 'nameInput', 'Morning Exercise'), 'Name input should receive text')
        self.assertTrue(safe_press_back(driver), 'Keyboard should close before saving')
        EditHabitPage.save(driver)
        self.assertTrue(
            wait_for_text(driver, L['habit_changed'], timeout=5),
            'Habit changed toast should appear'
        )
        self.assertTrue(
            wait_for_text(driver, 'Morning Exercise', timeout=5),
            'Updated name should appear in list'
        )
        self.assertTrue(
            wait_for_absent(driver, 'Exercise', timeout=3),
            'Original habit name should no longer be visible after save'
        )
        restart_app()
        self.assertTrue(wait_for_text(driver, 'Morning Exercise', timeout=5),
                        'Saved edit did not persist after relaunch')
        self.assertTrue(wait_for_absent(driver, 'Exercise', timeout=2),
                        'Saved edit inserted a second row instead of updating the habit')

    # ── SPEC-005: Validate empty name ──────────────────────────────────

    def test_empty_name_validation(self):
        """SPEC-005: Empty name shows error and blocks save."""
        driver = self.driver
        EditHabitPage.open_create(driver, habit_type='yes_no')
        # Don't type anything - leave name empty
        # The name field starts empty, so just try to save
        EditHabitPage.save(driver)
        # Wait a moment for validation to process
        import time
        time.sleep(1.0)
        self.assertTrue(
            wait_for_text(driver, L['cannot_be_blank'], timeout=5),
            'Cannot be blank error should appear on empty name'
        )
        # Activity should NOT close
        self.assertTrue(
            exists_safe(driver, BY.id('nameInput')),
            'Edit screen should still be visible after validation error'
        )
        safe_press_back(driver)

    # ── SPEC-006: Validate empty target for numerical ──────────────────

    def test_empty_target_validation(self):
        """SPEC-006: Empty target value shows error for numerical habit."""
        driver = self.driver
        EditHabitPage.open_create(driver, habit_type='measurable')
        EditHabitPage.set_name(driver, 'Steps')
        # Don't fill target - leave it empty, then try to save
        EditHabitPage.save(driver)
        import time
        time.sleep(1.5)
        # Validation error should appear - scroll down to find it by ID
        scroll_to_id(driver, 'targetInput', max_swipes=3)
        self.assertTrue(
            wait_for_text(driver, L['cannot_be_blank'], timeout=5),
            'Cannot be blank error should appear on empty/zero target'
        )
        safe_press_back(driver)
        self.assertTrue(
            wait_for_text(driver, L['no_habits_found'], timeout=3) or
            exists_safe(driver, BY.id('actionCreateHabit')),
            'Main list should be visible after leaving invalid numerical form'
        )
        self.assertFalse(
            wait_for_text(driver, 'Steps', timeout=1),
            'Invalid numerical habit should not be created'
        )

    # ── SPEC-007: Delete habit via selection menu ──────────────────────

    def test_delete_selection_confirm(self):
        """SPEC-007: Delete selected habits with confirmation."""
        driver = self.driver
        self.assertTrue(long_click_text(driver, 'Exercise'), 'Exercise should enter selection mode')
        self.assertTrue(tap_text(driver, L['delete']))
        self.assertTrue(
            wait_for_text(driver, L['delete'], timeout=3),
            'Delete confirmation dialog should appear'
        )
        self.assertTrue(tap_text(driver, L['no']), 'Deletion should be cancellable')
        self.assertTrue(wait_for_text(driver, 'Exercise', timeout=3),
                        'Cancelling deletion removed the selected habit')
        restart_app()
        self.assertTrue(wait_for_text(driver, 'Exercise', timeout=5),
                        'Cancelled deletion changed persisted state')

        self.assertTrue(long_click_text(driver, 'Exercise'), 'Exercise should enter selection mode')
        self.assertTrue(tap_text(driver, L['delete']))
        self.assertTrue(tap_text(driver, L['yes']))
        self.assertTrue(
            wait_for_absent(driver, 'Exercise', timeout=5),
            'Habit should be removed from list after deletion'
        )
        restart_app()
        self.assertTrue(wait_for_absent(driver, 'Exercise', timeout=5),
                        'Confirmed deletion did not persist after relaunch')
        self.assertTrue(wait_for_text(driver, 'Read', timeout=3),
                        'Deleting Exercise removed an unrelated habit')

    # ── SPEC-008: Cancel delete habit ──────────────────────────────────

    def test_delete_selection_cancel(self):
        """SPEC-008: Canceling delete dialog leaves habits intact."""
        driver = self.driver
        guard = StateGuard(baseline_id='seeded_habits', must_restore=True)
        guard.load_baseline_state(driver)
        long_click_text(driver, 'Exercise')
        tap_text(driver, L['delete'])
        tap_text(driver, L['no'])
        # Habit should still be visible
        self.assertTrue(
            wait_for_text(driver, 'Exercise', timeout=3),
            'Habit should still be visible after canceling delete'
        )
        guard.restore_baseline_state(driver)

    # ── SPEC-009: Delete from show habit menu ──────────────────────────

    def test_delete_from_show_habit(self):
        """SPEC-009: Delete from show habit menu closes activity."""
        driver = self.driver
        guard = StateGuard(baseline_id='seeded_habits', must_restore=True)
        guard.load_baseline_state(driver)
        self.assertTrue(tap_text(driver, 'Exercise'), 'Exercise detail should open from the list')
        wait_for_text(driver, 'Exercise', timeout=5)
        from .pages import ShowHabitPage
        self.assertTrue(ShowHabitPage.tap_menu(driver), 'Detail overflow should be tappable')
        self.assertTrue(tap_text(driver, L['delete']), 'Detail Delete action should be tappable')
        self.assertTrue(tap_text(driver, L['yes']), 'Delete confirmation should be confirmable')
        # Activity should finish, returning to list
        self.assertTrue(wait_for_absent(driver, 'Exercise', timeout=5),
                        'Habit should be removed; show habit activity should close')
        self.assertTrue(wait_for_text(driver, 'Read', timeout=3),
                        'Deleting the selected habit removed an unrelated habit')
        restart_app()
        self.assertTrue(wait_for_absent(driver, 'Exercise', timeout=5),
                        'Deleted habit should remain absent after the list is reloaded')
        self.assertTrue(wait_for_text(driver, 'Read', timeout=3),
                        'Unrelated habit disappeared after reloading the deletion')
        guard.restore_baseline_state(driver)

    # ── SPEC-010: Dismiss habit type dialog ─────────────────────────────

    def test_dismiss_type_dialog(self):
        """SPEC-010: Dismissing habit type dialog does nothing."""
        driver = self.driver
        MainPage.tap_fab(driver)
        wait_for_text(driver, L['habit_type_yes_no'], timeout=3)
        safe_press_back(driver)
        # Should return to main list, no new screen
        self.assertTrue(
            wait_for_text(driver, L['no_habits_found'], timeout=3) or
            exists_safe(driver, BY.id('actionCreateHabit')),
            'Main list should be visible after dialog dismiss'
        )

    # ── SPEC-011: Up/back discards changes ─────────────────────────────

    def test_up_discards_changes(self):
        """SPEC-011: Up/back from edit discards unsaved changes."""
        driver = self.driver
        self.assertTrue(
            wait_for_text(driver, 'Exercise', timeout=10),
            'Exercise habit should be visible before edit'
        )
        long_click_text(driver, 'Exercise')
        self.assertTrue(
            wait_for_text(driver, L['edit'], timeout=3),
            'Selection menu should show Edit option'
        )
        tap_text(driver, L['edit'])
        self.assertTrue(
            wait_for_text(driver, L['edit_habit'], timeout=5),
            'Edit habit screen should be visible'
        )
        self.assertTrue(tap_id(driver, 'nameInput'))
        self.assertTrue(input_text(driver, 'nameInput', ''))
        self.assertTrue(input_text(driver, 'nameInput', 'Should Not Save'))
        self.assertTrue(safe_press_back(driver))
        if wait_for_text(driver, L['edit_habit'], timeout=1):
            self.assertTrue(safe_press_back(driver))
        self.assertTrue(
            wait_for_text(driver, 'Exercise', timeout=5),
            'Original name should be preserved after discarding edit'
        )
        self.assertFalse(
            exists_safe(driver, BY.text('Should Not Save')),
            'Unsaved name should NOT appear'
        )
        restart_app()
        self.assertTrue(wait_for_text(driver, 'Exercise', timeout=5),
                        'Original name was not preserved across relaunch')
        self.assertTrue(wait_for_absent(driver, 'Should Not Save', timeout=2),
                        'Unsaved edit leaked into persisted list state')
        self.assertTrue(tap_text(driver, 'Exercise'))
        self.assertTrue(wait_for_text(driver, 'Did you exercise today?', timeout=5),
                        'Discarding a name edit corrupted the original habit detail')
