# -*- coding: utf-8 -*-
"""Data-backed frequency creation and persistence oracles."""
import unittest

from .helpers import (
    StateGuard,
    get_driver,
    input_text,
    release_driver,
    restart_app,
    safe_press_back,
    component_text_by_id,
    scroll_to_id,
    tap_habit_by_name,
    tap_id,
    tap_text,
    wait_for_layout_absent,
    wait_for_layout_text,
    wait_for_text,
)
from .pages import EditHabitPage, ShowHabitPage


class FrequencyScheduleBusinessBehavior(unittest.TestCase):
    """Verify that frequency controls write habit-scoped durable state."""

    @classmethod
    def setUpClass(cls):
        cls.driver = get_driver()

    @classmethod
    def tearDownClass(cls):
        release_driver()

    def setUp(self):
        self.guard = StateGuard(
            baseline_id='seeded_habits',
            allowed_mutations={'db_habits'},
            must_restore=True,
        )
        self.guard.load_baseline_state(self.driver)

    def tearDown(self):
        self.guard.restore_baseline_state(self.driver)

    def _open_weekly_form(self, habit_name):
        driver = self.driver
        EditHabitPage.open_create(driver, habit_type='yes_no')
        self.assertTrue(tap_id(driver, 'nameInput'), 'Name input should be reachable')
        self.assertTrue(input_text(driver, 'nameInput', habit_name), 'Name should be entered')
        self.assertEqual(component_text_by_id('nameInput'), habit_name,
                         'Name field should expose the entered live value')
        self.assertTrue(safe_press_back(driver), 'Keyboard should close before frequency selection')
        self.assertTrue(scroll_to_id(driver, 'boolean_frequency_picker', max_swipes=6))
        self.assertTrue(tap_id(driver, 'boolean_frequency_picker'))
        self.assertTrue(wait_for_text(driver, 'times per week', timeout=5))
        self.assertTrue(tap_id(driver, 'weeklyFrequencyOption'))
        self.assertTrue(tap_text(driver, 'OK'))
        self.assertTrue(wait_for_layout_text(driver, '3 times per week', timeout=5))

    def _save_weekly(self, habit_name):
        self._open_weekly_form(habit_name)
        EditHabitPage.save(self.driver)
        self.assertTrue(wait_for_text(self.driver, habit_name, timeout=8))

    def _assert_weekly_after_relaunch(self, habit_name):
        restart_app()
        self.assertTrue(tap_habit_by_name(self.driver, habit_name) or
                        tap_text(self.driver, habit_name))
        self.assertTrue(wait_for_layout_text(self.driver, '3 times per week', timeout=8))

    def test_frequency_01_create_form_keeps_entered_name(self):
        habit_name = 'Freq Name Probe'
        self._save_weekly(habit_name)
        self._assert_weekly_after_relaunch(habit_name)
        self.assertTrue(wait_for_text(self.driver, habit_name, timeout=4),
                        'Entered name was not bound to the persisted weekly habit')

    def test_frequency_02_weekly_option_updates_form_summary(self):
        habit_name = 'Freq Summary Probe'
        self._open_weekly_form(habit_name)
        self.assertTrue(wait_for_layout_text(self.driver, '3 times per week', timeout=3))
        EditHabitPage.save(self.driver)
        self._assert_weekly_after_relaunch(habit_name)

    def test_frequency_03_saving_adds_habit_to_main_list(self):
        habit_name = 'Freq Insert Probe'
        self._save_weekly(habit_name)
        self.assertTrue(wait_for_text(self.driver, 'Exercise', timeout=4),
                        'Saving the weekly habit replaced the public fixture')
        restart_app()
        self.assertTrue(wait_for_text(self.driver, habit_name, timeout=8),
                        'Saved weekly habit did not remain in the list')
        self.assertTrue(wait_for_text(self.driver, 'Exercise', timeout=4),
                        'Saved weekly habit corrupted an unrelated row')

    def test_frequency_04_saved_detail_renders_weekly_schedule(self):
        habit_name = 'Freq Detail Probe'
        self._save_weekly(habit_name)
        self.assertTrue(tap_habit_by_name(self.driver, habit_name) or
                        tap_text(self.driver, habit_name))
        self.assertTrue(wait_for_layout_text(self.driver, '3 times per week', timeout=8))

    def test_frequency_05_schedule_is_scoped_after_reopen(self):
        habit_name = 'Freq Scope Probe'
        self._save_weekly(habit_name)
        self._assert_weekly_after_relaunch(habit_name)
        self.assertTrue(safe_press_back(self.driver))
        self.assertTrue(tap_habit_by_name(self.driver, 'Exercise') or
                        tap_text(self.driver, 'Exercise'))
        self.assertTrue(wait_for_layout_text(self.driver, 'Every day', timeout=8))
        self.assertTrue(wait_for_layout_absent(self.driver, '3 times per week', timeout=3),
                        'Weekly schedule leaked into Exercise')

    def test_frequency_06_invalid_custom_normalizes_to_every_day(self):
        driver = self.driver
        habit_name = 'Invalid Frequency Probe'
        EditHabitPage.open_create(driver, habit_type='yes_no')
        self.assertTrue(tap_id(driver, 'nameInput'))
        self.assertTrue(input_text(driver, 'nameInput', habit_name))
        self.assertTrue(safe_press_back(driver))
        self.assertTrue(scroll_to_id(driver, 'boolean_frequency_picker', max_swipes=6))
        self.assertTrue(tap_id(driver, 'boolean_frequency_picker'))
        self.assertTrue(tap_id(driver, 'customFrequencyOption'))
        self.assertTrue(input_text(driver, 'customFrequencyNumerator', '5'))
        self.assertTrue(input_text(driver, 'customFrequencyDenominator', '3'))
        self.assertEqual(component_text_by_id('customFrequencyNumerator'), '5')
        self.assertEqual(component_text_by_id('customFrequencyDenominator'), '3')
        self.assertTrue(safe_press_back(driver))
        self.assertTrue(tap_text(driver, 'OK'))
        self.assertTrue(wait_for_layout_text(driver, 'Every day', timeout=5))
        EditHabitPage.save(driver)
        self.assertTrue(wait_for_text(driver, habit_name, timeout=8))
        restart_app()
        self.assertTrue(tap_habit_by_name(driver, habit_name) or tap_text(driver, habit_name))
        self.assertTrue(wait_for_layout_text(driver, 'Every day', timeout=8),
                        'Normalized 1/1 frequency did not persist')


if __name__ == '__main__':
    unittest.main()
