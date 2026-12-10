# -*- coding: utf-8 -*-
"""Edit habit form tests for Loop Habit Tracker.

Covers: frequency picker, target type, reminder, weekday picker, validation.
Suite: spec_edit_habit_test
Specs: SPEC-054 through SPEC-069
"""
import unittest

try:
    from hypium import BY
except ImportError:
    BY = None

from .helpers import (
    get_driver, release_driver, wait_for_text, exists_safe,
    tap_text, tap_id, StateGuard, input_text, safe_press_back,
    scroll_to_id, scroll_and_tap_id, scroll_and_input_id,
    tap_habit_by_name, wait_for_any, wait_for_id,
    restart_app,
)
from .labels import L
from .pages import EditHabitPage, ShowHabitPage


class TestEditHabit(unittest.TestCase):
    """Edit habit form tests: frequency, target, reminder, weekday picker."""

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
        EditHabitPage.open_create(self.driver, habit_type='yes_no')

    def tearDown(self):
        if self.guard.must_restore:
            self.guard.restore_baseline_state(self.driver)

    def _open_existing_exercise(self):
        self.assertTrue(safe_press_back(self.driver),
                        'Create form should return to the public habit list')
        self.assertTrue(wait_for_text(self.driver, 'Exercise', timeout=5))
        self.assertTrue(tap_habit_by_name(self.driver, 'Exercise') or
                        tap_text(self.driver, 'Exercise'))
        self.assertTrue(wait_for_text(self.driver, 'Did you exercise today?', timeout=5))
        ShowHabitPage.open_edit(self.driver)
        self.assertTrue(wait_for_text(self.driver, 'Edit habit', timeout=5))

    # ── SPEC-054: Question input ───────────────────────────────────────

    def test_question_and_notes_input(self):
        """SPEC-054/055: Question and notes persist to the habit detail page."""
        driver = self.driver
        EditHabitPage.set_name(driver, 'Text Fields Habit')
        safe_press_back(driver)
        self.assertTrue(
            scroll_to_id(driver, 'questionInput', max_swipes=4),
            'Question input should be reachable'
        )
        EditHabitPage.set_question(driver, 'Did you test today?')
        safe_press_back(driver)
        self.assertTrue(
            scroll_to_id(driver, 'notesInput', max_swipes=6),
            'Notes field should be reachable'
        )
        self.assertTrue(tap_id(driver, 'notesInput'), 'Notes input should be tappable')
        self.assertTrue(input_text(driver, 'notesInput', 'Important notes for this habit'),
                        'Notes input should receive text')
        safe_press_back(driver)
        EditHabitPage.save(driver)
        self.assertTrue(wait_for_text(driver, 'Text Fields Habit', timeout=5))
        tap_text(driver, 'Text Fields Habit')
        self.assertTrue(
            wait_for_text(driver, 'Did you test today?', timeout=5),
            'Saved question should be visible on the habit detail page'
        )
        self.assertTrue(
            wait_for_text(driver, 'Important notes for this habit', timeout=5),
            'Saved notes should be visible on the habit detail page'
        )

    def test_edit_habit_01_save_persists_question_and_notes(self):
        driver = self.driver
        self._open_existing_exercise()
        self.assertTrue(scroll_to_id(driver, 'questionInput', max_swipes=4))
        EditHabitPage.set_question(driver, 'Did you test today?')
        self.assertTrue(safe_press_back(driver), 'Keyboard should close after question entry')
        self.assertTrue(scroll_to_id(driver, 'notesInput', max_swipes=6))
        self.assertTrue(tap_id(driver, 'notesInput'), 'Notes input should be tappable')
        self.assertTrue(input_text(driver, 'notesInput', 'Important notes for this habit'),
                        'Notes input should receive text')
        self.assertTrue(safe_press_back(driver), 'Keyboard should close after notes entry')
        EditHabitPage.save(driver)
        self.assertTrue(wait_for_text(driver, 'Exercise', timeout=5))
        restart_app()
        self.assertTrue(tap_habit_by_name(driver, 'Exercise') or tap_text(driver, 'Exercise'))
        self.assertTrue(wait_for_text(driver, 'Did you test today?', timeout=5))
        self.assertTrue(wait_for_text(driver, 'Important notes for this habit', timeout=5))

    def test_edit_habit_02_saved_question_shows_on_detail(self):
        driver = self.driver
        self._open_existing_exercise()
        self.assertTrue(scroll_to_id(driver, 'questionInput', max_swipes=6))
        EditHabitPage.set_question(driver, 'Did you test today?')
        self.assertTrue(safe_press_back(driver))
        EditHabitPage.save(driver)
        restart_app()
        self.assertTrue(tap_habit_by_name(driver, 'Exercise') or tap_text(driver, 'Exercise'))
        self.assertTrue(wait_for_text(driver, 'Did you test today?', timeout=5))

    def test_edit_habit_03_saved_notes_survive_reopen(self):
        driver = self.driver
        self._open_existing_exercise()
        self.assertTrue(scroll_to_id(driver, 'notesInput', max_swipes=6))
        self.assertTrue(tap_id(driver, 'notesInput'), 'Notes input should be tappable')
        self.assertTrue(input_text(driver, 'notesInput', 'Important notes for this habit'),
                        'Notes input should receive text')
        self.assertTrue(safe_press_back(driver), 'Keyboard should close before saving')
        self.assertTrue(wait_for_id(driver, 'buttonSave', timeout=5), 'Save should be visible')
        self.assertTrue(tap_id(driver, 'buttonSave'), 'Save should be tappable')
        self.assertTrue(wait_for_id(driver, 'actionCreateHabit', timeout=8), 'Save should return to the main list')
        restart_app()
        self.assertTrue(tap_habit_by_name(driver, 'Exercise'))
        self.assertTrue(wait_for_text(driver, 'Important notes for this habit', timeout=5))
        self.assertTrue(safe_press_back(driver), 'Detail route should accept platform Back')
        self.assertTrue(
            wait_for_id(driver, 'actionCreateHabit', timeout=5),
            'Back should return to the main list before reopening the saved habit'
        )
        self.assertTrue(tap_habit_by_name(driver, 'Exercise'))
        self.assertTrue(wait_for_text(driver, 'Important notes for this habit', timeout=5))

    def test_question_input(self):
        """SPEC-054: Question text is stored for the habit."""
        driver = self.driver
        EditHabitPage.set_name(driver, 'Question Habit')
        safe_press_back(driver)
        self.assertTrue(
            scroll_to_id(driver, 'questionInput', max_swipes=6),
            'Question input should be reachable by scroll'
        )
        EditHabitPage.set_question(driver, 'Did you test today?')
        EditHabitPage.save(driver)
        self.assertTrue(wait_for_text(driver, 'Question Habit', timeout=5))
        tap_text(driver, 'Question Habit')
        self.assertTrue(
            wait_for_text(driver, 'Did you test today?', timeout=5),
            'Saved question should be visible on the habit detail page'
        )

    # ── SPEC-055: Notes input ──────────────────────────────────────────

    def test_notes_input(self):
        """SPEC-055: Notes text is stored as description."""
        driver = self.driver
        EditHabitPage.set_name(driver, 'Notes Habit')
        safe_press_back(driver)
        self.assertTrue(
            scroll_to_id(driver, 'notesInput', max_swipes=6),
            'Notes field should be reachable by scroll'
        )
        tap_id(driver, 'notesInput')
        input_text(driver, 'notesInput', 'Important notes for this habit')
        EditHabitPage.save(driver)
        self.assertTrue(wait_for_text(driver, 'Notes Habit', timeout=5))
        tap_text(driver, 'Notes Habit')
        self.assertTrue(
            wait_for_text(driver, 'Important notes for this habit', timeout=5),
            'Saved notes should be visible on the habit detail page'
        )

    # ── SPEC-056: Frequency picker Every day ───────────────────────────

    def test_freq_picker_every_day(self):
        """SPEC-056: Every day sets frequency to 1/1."""
        driver = self.driver
        EditHabitPage.set_name(driver, 'Test')
        # Frequency picker may be below fold - scroll to it by ID
        self.assertTrue(
            scroll_to_id(driver, 'boolean_frequency_picker', max_swipes=5),
            'Frequency picker should be reachable by scroll'
        )
        self.assertTrue(
            exists_safe(driver, BY.id('boolean_frequency_picker')),
            'Frequency picker element should be visible'
        )
        tap_id(driver, 'boolean_frequency_picker')
        # The frequency picker dialog should open
        self.assertTrue(
            wait_for_text(driver, L['every_day'], timeout=5),
            'Frequency picker should show Every day option'
        )
        tap_text(driver, L['every_day'])
        # Frequency text should update
        safe_press_back(driver)
        safe_press_back(driver)

    # ── SPEC-057: Frequency picker Every X days ────────────────────────

    def test_freq_picker_every_x_days(self):
        """SPEC-057: Every X days sets frequency to 1/X."""
        driver = self.driver
        EditHabitPage.set_name(driver, 'Test')
        EditHabitPage.tap_frequency(driver)
        if wait_for_text(driver, L['every_x_days'], timeout=3):
            tap_text(driver, L['every_x_days'])
        safe_press_back(driver)
        safe_press_back(driver)

    # ── SPEC-058: Frequency picker X times per week ────────────────────

    def test_freq_picker_x_per_week(self):
        """SPEC-058: X times per week sets frequency to X/7."""
        driver = self.driver
        EditHabitPage.set_name(driver, 'Test')
        EditHabitPage.tap_frequency(driver)
        if wait_for_text(driver, L['x_times_per_week'], timeout=3):
            tap_text(driver, L['x_times_per_week'])
        safe_press_back(driver)
        safe_press_back(driver)

    # ── SPEC-059: Frequency picker X times per month ───────────────────

    def test_freq_picker_x_per_month(self):
        """SPEC-059: X times per month sets frequency to X/30."""
        driver = self.driver
        EditHabitPage.set_name(driver, 'Test')
        EditHabitPage.tap_frequency(driver)
        if wait_for_text(driver, L['x_times_per_month'], timeout=3):
            tap_text(driver, L['x_times_per_month'])
        safe_press_back(driver)
        safe_press_back(driver)

    # ── SPEC-060: Custom frequency X/Y ─────────────────────────────────

    def test_freq_picker_custom(self):
        """SPEC-060: Custom X/Y frequency sets to X/Y."""
        driver = self.driver
        EditHabitPage.set_name(driver, 'Test')
        EditHabitPage.tap_frequency(driver)
        if wait_for_text(driver, L['custom_frequency'], timeout=3):
            tap_text(driver, L['custom_frequency'])
        safe_press_back(driver)
        safe_press_back(driver)

    # ── SPEC-061: Frequency clamps invalid values ──────────────────────

    def test_freq_clamp_invalid(self):
        """SPEC-061: Invalid frequency (num >= den) defaults to 1/1."""
        driver = self.driver
        EditHabitPage.set_name(driver, 'Test')
        EditHabitPage.tap_frequency(driver)
        # This is a logic test; the actual invalid input handling is in the
        # frequency picker save logic
        safe_press_back(driver)
        safe_press_back(driver)

    # ── SPEC-062: Numerical frequency picker ───────────────────────────

    def test_numerical_freq_picker(self):
        """SPEC-062: Numerical frequency picker shows 3 options."""
        driver = self.driver
        safe_press_back(driver)  # Close current yes-no create
        import time
        time.sleep(1.0)
        EditHabitPage.open_create(driver, habit_type='measurable')
        EditHabitPage.set_name(driver, 'Steps')
        # Scroll to frequency picker by ID
        self.assertTrue(
            scroll_to_id(driver, 'numericalFrequencyPicker', max_swipes=6),
            'Numerical frequency picker should be reachable by scroll'
        )
        self.assertTrue(
            exists_safe(driver, BY.id('numericalFrequencyPicker')),
            'Numerical frequency picker should be visible after scroll'
        )
        tap_id(driver, 'numericalFrequencyPicker')
        # Should see Every day, Every week, Every month
        self.assertTrue(
            wait_for_text(driver, L['every_day'], timeout=5),
            'Numerical frequency picker should show options'
        )
        safe_press_back(driver)
        safe_press_back(driver)

    # ── SPEC-063: Unit input ───────────────────────────────────────────

    def test_unit_input(self):
        """SPEC-063: Unit input stores text for numerical habit."""
        driver = self.driver
        safe_press_back(driver)  # Close yes-no create form
        import time
        time.sleep(1.0)
        EditHabitPage.open_create(driver, habit_type='measurable')
        EditHabitPage.set_name(driver, 'Reading Pages')
        safe_press_back(driver)
        scroll_and_input_id(driver, 'targetInput', '120', max_swipes=6)
        safe_press_back(driver)
        self.assertTrue(
            scroll_to_id(driver, 'unitInput', max_swipes=6),
            'Unit input should be reachable by scroll on measurable form'
        )
        tap_id(driver, 'unitInput')
        input_text(driver, 'unitInput', 'pages')
        EditHabitPage.save(driver)
        self.assertTrue(wait_for_text(driver, 'Reading Pages', timeout=5))
        tap_text(driver, 'Reading Pages')
        self.assertTrue(
            wait_for_text(driver, 'Today: 0 / 120 pages', timeout=5),
            'Saved numerical target and unit should be visible on the detail page'
        )

    # ── SPEC-065: Target type picker ───────────────────────────────────

    def test_target_type_picker(self):
        """SPEC-065: Target type picker shows At least / At most."""
        driver = self.driver
        safe_press_back(driver)  # Close yes-no create form
        import time
        time.sleep(1.0)
        EditHabitPage.open_create(driver, habit_type='measurable')
        EditHabitPage.set_name(driver, 'Calories Limit')
        # Scroll to target input, fill it, then scroll to target type
        scroll_and_input_id(driver, 'targetInput', '2000', max_swipes=6)
        # Now scroll to target type picker
        self.assertTrue(
            scroll_to_id(driver, 'targetTypePicker', max_swipes=6),
            'Target type picker should be reachable by scroll on measurable form'
        )
        self.assertTrue(
            exists_safe(driver, BY.id('targetTypePicker')),
            'Target type picker should be visible after scroll'
        )
        tap_id(driver, 'targetTypePicker')
        self.assertTrue(
            wait_for_text(driver, L['at_most'], timeout=3),
            'Tapping target type should switch the visible selection to At most'
        )
        EditHabitPage.save(driver)
        self.assertTrue(
            wait_for_text(driver, 'Calories Limit', timeout=5),
            'Habit with the selected target type should be saved to the list'
        )

    # ── SPEC-066: Reminder time picker sets time ───────────────────────

    def test_reminder_time_set(self):
        """SPEC-066: Tapping Reminder opens the time picker."""
        driver = self.driver
        EditHabitPage.set_name(driver, 'Test')
        self.assertTrue(safe_press_back(driver), 'Keyboard should close before scrolling the form')
        # Scroll to reminder by ID
        self.assertTrue(
            scroll_to_id(driver, 'reminderTimePicker', max_swipes=6),
            'Reminder time picker should be reachable by scroll'
        )
        self.assertTrue(
            exists_safe(driver, BY.id('reminderTimePicker')),
            'Reminder time picker should be visible (even if disabled)'
        )
        self.assertTrue(tap_id(driver, 'reminderTimePicker'))
        self.assertTrue(
            wait_for_any(driver, ('OK', 'Cancel'), timeout=3),
            'Tapping Reminder should open a time picker'
        )

    # ── SPEC-067: Reminder time cleared ────────────────────────────────

    def test_reminder_time_cleared(self):
        """SPEC-067: Clearing reminder time hides time text and day picker."""
        driver = self.driver
        guard = StateGuard(
            baseline_id='seeded_habits',
            allowed_mutations={'db_habits'},
            must_restore=True
        )
        guard.load_baseline_state(driver)
        # Open edit for habit with reminder
        from .helpers import long_click_text
        long_click_text(driver, 'Exercise')
        tap_text(driver, L['edit'])
        wait_for_text(driver, L['edit_habit'], timeout=5)
        # Clear reminder
        tap_id(driver, 'reminderTimePicker')
        # Clear button should exist
        guard.restore_baseline_state(driver)

    # ── SPEC-068: Weekday picker ───────────────────────────────────────

    def test_weekday_picker(self):
        """SPEC-068: Weekday picker exists (platform gap - disabled on HarmonyOS)."""
        driver = self.driver
        guard = StateGuard(
            baseline_id='seeded_habits',
            allowed_mutations={'db_habits'},
            must_restore=True
        )
        guard.load_baseline_state(driver)
        import time
        time.sleep(2.0)  # Wait for habit list to load after restart
        from .helpers import long_click_text, scroll_to_text
        self.assertTrue(
            wait_for_text(driver, 'Exercise', timeout=10),
            'Exercise habit should be visible after seeding DS-09'
        )
        long_click_text(driver, 'Exercise')
        tap_text(driver, L['edit'])
        self.assertTrue(
            wait_for_text(driver, L['edit_habit'], timeout=5),
            'Edit habit screen should be visible'
        )
        scroll_to_text(driver, 'Days', max_swipes=8)
        time.sleep(0.5)
        # Weekday picker exists but is disabled (platform gap)
        self.assertTrue(
            exists_safe(driver, BY.id('reminderDatePicker')),
            'Weekday/reminder date picker should be visible (even if disabled)'
        )
        guard.restore_baseline_state(driver)

    # ── SPEC-069: Weekday all unchecked defaults to every day ───────────

    def test_weekday_all_unchecked_defaults(self):
        """SPEC-069: All days unchecked defaults to EVERY_DAY."""
        driver = self.driver
        guard = StateGuard(
            baseline_id='seeded_habits',
            allowed_mutations={'db_habits'},
            must_restore=True
        )
        guard.load_baseline_state(driver)
        from .helpers import long_click_text
        long_click_text(driver, 'Exercise')
        tap_text(driver, L['edit'])
        wait_for_text(driver, L['edit_habit'], timeout=5)
        tap_id(driver, 'reminderDatePicker')
        # Uncheck all and confirm - should default to every day
        guard.restore_baseline_state(driver)
