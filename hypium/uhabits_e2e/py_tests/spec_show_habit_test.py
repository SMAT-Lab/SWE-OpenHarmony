# -*- coding: utf-8 -*-
"""Show-habit detail tests for Loop Habit Tracker."""
import unittest

try:
    from hypium import BY
except ImportError:
    BY = None

from .helpers import (
    get_driver, release_driver, wait_for_text, exists_safe, tap_text, tap_id,
    tap_habit_by_name, StateGuard, scroll_to_text, safe_press_back,
    restart_app, wait_for_id, component_state_by_id, component_text_by_id,
    input_text, wait_for_absent,
)
from .pages import ShowHabitPage


class TestShowHabitDetail(unittest.TestCase):
    """Verify data-backed habit detail, statistics, and edit surfaces."""

    @classmethod
    def setUpClass(cls):
        cls.driver = get_driver()

    @classmethod
    def tearDownClass(cls):
        release_driver()

    def _open_habit_detail(self, fixture_name, habit_name, expected_question):
        guard = StateGuard(baseline_id=fixture_name, must_restore=True)
        guard.load_baseline_state(self.driver)
        self.assertTrue(
            wait_for_text(self.driver, habit_name, timeout=10),
            f'{habit_name} should be present in seeded list {fixture_name}'
        )
        self.assertTrue(
            tap_habit_by_name(self.driver, habit_name) or tap_text(self.driver, habit_name),
            f'{habit_name} should be tappable from the habit list'
        )
        self.assertTrue(
            wait_for_text(self.driver, expected_question, timeout=5),
            'Opening a habit should render its stored question on the detail page'
        )
        return guard

    def _open_history_editor(self):
        self.assertTrue(
            scroll_to_text(self.driver, 'History', max_swipes=6),
            'History card should be reachable on the detail page'
        )
        self.assertTrue(
            scroll_to_text(self.driver, 'Edit', max_swipes=4) or
            wait_for_text(self.driver, 'Edit', timeout=1),
            'History card Edit affordance should be reachable'
        )
        self.assertTrue(tap_text(self.driver, 'Edit'), 'History card Edit action should be tappable')
        self.assertTrue(wait_for_text(self.driver, 'History Editor', timeout=5))
        self.assertTrue(wait_for_id(self.driver, 'historyDay_15', timeout=5),
                        'Public history-day anchors should be available')

    @staticmethod
    def _numeric_component_value(component_id):
        value = component_text_by_id(component_id)
        digits = ''.join(character for character in value if character.isdigit() or character == '-')
        if not digits or digits == '-':
            raise AssertionError(f'Numeric accessibility value missing for {component_id}: {value!r}')
        return int(digits)

    def test_yes_no_detail_renders_seeded_stats(self):
        guard = self._open_habit_detail(
            'seeded_habits', 'Exercise', 'Did you exercise today?'
        )
        try:
            for text in ('Daily exercise routine', 'Overview', 'Score',
                         'Current', 'Best', 'Total'):
                self.assertTrue(
                    wait_for_text(self.driver, text, timeout=3) or
                    scroll_to_text(self.driver, text, max_swipes=5),
                    f'{text} should be visible on the Exercise detail page'
                )
            self.assertTrue(
                scroll_to_text(self.driver, '6 entries recorded', max_swipes=6),
                'Seeded Exercise history should report the recorded entry count'
            )
            self.assertTrue(
                scroll_to_text(self.driver, 'Best streaks', max_swipes=4),
                'Seeded Exercise history should compute streak content'
            )
        finally:
            guard.restore_baseline_state(self.driver)

    def test_yes_no_detail_01_loads_stored_question(self):
        guard = self._open_habit_detail(
            'seeded_habits', 'Exercise', 'Did you exercise today?'
        )
        try:
            ShowHabitPage.open_edit(self.driver)
            self.assertTrue(wait_for_text(self.driver, 'Edit habit', timeout=5))
            self.assertTrue(scroll_to_text(self.driver, 'Question', max_swipes=4))
            self.assertTrue(tap_id(self.driver, 'questionInput'))
            self.assertTrue(input_text(self.driver, 'questionInput', ''))
            self.assertTrue(input_text(self.driver, 'questionInput', 'Did Exercise detail update?'))
            self.assertTrue(safe_press_back(self.driver))
            self.assertTrue(scroll_to_text(self.driver, 'Notes', max_swipes=6))
            self.assertTrue(tap_id(self.driver, 'notesInput'))
            self.assertTrue(input_text(self.driver, 'notesInput', 'Updated Exercise detail notes'))
            self.assertTrue(safe_press_back(self.driver))
            self.assertTrue(tap_id(self.driver, 'buttonSave'))
            restart_app()
            self.assertTrue(tap_habit_by_name(self.driver, 'Exercise') or
                            tap_text(self.driver, 'Exercise'))
            for expected in ('Did Exercise detail update?', 'Updated Exercise detail notes',
                             'Overview', 'Score', 'Current', 'Best', 'Total'):
                self.assertTrue(
                    wait_for_text(self.driver, expected, timeout=3) or
                    scroll_to_text(self.driver, expected, max_swipes=5),
                    f'Exercise detail did not retain {expected!r}',
                )
        finally:
            guard.restore_baseline_state(self.driver)

    def test_yes_no_detail_02_renders_notes_and_overview_sections(self):
        guard = self._open_habit_detail('seeded_habits', 'Exercise', 'Did you exercise today?')
        try:
            for text in ('Daily exercise routine', 'Overview', 'Score',
                         'Current', 'Best', 'Total'):
                self.assertTrue(
                    wait_for_text(self.driver, text, timeout=3) or
                    scroll_to_text(self.driver, text, max_swipes=5),
                    f'{text} should be visible on the Exercise detail page'
                )
        finally:
            guard.restore_baseline_state(self.driver)

    def test_yes_no_detail_03_derives_history_and_best_streak_content(self):
        guard = self._open_habit_detail('seeded_habits', 'Exercise', 'Did you exercise today?')
        try:
            self.assertTrue(scroll_to_text(self.driver, '6 entries recorded', max_swipes=6))
            self.assertTrue(scroll_to_text(self.driver, 'Best streaks', max_swipes=4))
        finally:
            guard.restore_baseline_state(self.driver)

    def test_yes_no_detail_04_reopen_keeps_exercise_detail_data(self):
        guard = self._open_habit_detail('seeded_habits', 'Exercise', 'Did you exercise today?')
        try:
            self.assertTrue(scroll_to_text(self.driver, '6 entries recorded', max_swipes=6))
            safe_press_back(self.driver)
            self.assertTrue(
                tap_habit_by_name(self.driver, 'Exercise') or tap_text(self.driver, 'Exercise'),
                'Exercise should reopen from the list after returning from detail'
            )
            self.assertTrue(wait_for_text(self.driver, 'Did you exercise today?', timeout=5))
            self.assertTrue(scroll_to_text(self.driver, '6 entries recorded', max_swipes=6))
        finally:
            guard.restore_baseline_state(self.driver)

    def test_yes_no_detail_05_other_habit_does_not_reuse_exercise_data(self):
        guard = self._open_habit_detail(
            'seeded_habits', 'Exercise', 'Did you exercise today?'
        )
        try:
            ShowHabitPage.open_edit(self.driver)
            self.assertTrue(wait_for_text(self.driver, 'Edit habit', timeout=5))
            self.assertTrue(scroll_to_text(self.driver, 'Question', max_swipes=4))
            self.assertTrue(tap_id(self.driver, 'questionInput'))
            self.assertTrue(input_text(self.driver, 'questionInput', ''))
            self.assertTrue(input_text(self.driver, 'questionInput', 'Exercise scoped question'))
            self.assertTrue(safe_press_back(self.driver))
            self.assertTrue(tap_id(self.driver, 'buttonSave'))
            restart_app()
            self.assertTrue(tap_habit_by_name(self.driver, 'Exercise') or
                            tap_text(self.driver, 'Exercise'))
            self.assertTrue(wait_for_text(self.driver, 'Exercise scoped question', timeout=5),
                            'Exercise mutation did not persist before the scope check')
            self.assertTrue(safe_press_back(self.driver))
            self.assertTrue(tap_habit_by_name(self.driver, 'Walk') or
                            tap_text(self.driver, 'Walk'))
            self.assertTrue(wait_for_text(self.driver, 'How many steps today?', timeout=5))
            self.assertTrue(wait_for_text(self.driver, 'Step counter', timeout=3) or
                            scroll_to_text(self.driver, 'Step counter', max_swipes=4))
            self.assertTrue(wait_for_text(self.driver, 'Today: 12000 / 10000 steps', timeout=3) or
                            scroll_to_text(self.driver, 'Today: 12000 / 10000 steps', max_swipes=6))
            self.assertFalse(
                wait_for_text(self.driver, 'Exercise scoped question', timeout=1),
                'Walk detail reused the mutated Exercise question'
            )
        finally:
            guard.restore_baseline_state(self.driver)

    def test_history_editor_edit_persists_for_selected_habit(self):
        guard = self._open_habit_detail(
            'seeded_habits', 'Exercise', 'Did you exercise today?'
        )
        try:
            self._open_history_editor()
            before = component_state_by_id('historyDay_10')
            self.assertTrue(before, 'Exercise history cell state should be observable')
            self.assertTrue(tap_id(self.driver, 'historyDay_10'), 'Exercise history cell should be editable')
            changed = component_state_by_id('historyDay_10')
            self.assertTrue(changed)
            self.assertNotEqual(before, changed, 'History editor did not change the selected entry')
            self.assertTrue(tap_text(self.driver, 'Done'))

            restart_app()
            self.assertTrue(tap_habit_by_name(self.driver, 'Exercise') or tap_text(self.driver, 'Exercise'))
            self.assertTrue(wait_for_text(self.driver, 'Did you exercise today?', timeout=5))
            self._open_history_editor()
            persisted = component_state_by_id('historyDay_10')
            self.assertEqual(persisted, changed, 'History edit did not survive a natural process relaunch')
            self.assertTrue(tap_text(self.driver, 'Done'))
            self.assertTrue(safe_press_back(self.driver))

            self.assertTrue(wait_for_text(self.driver, 'Read', timeout=5))
            self.assertTrue(tap_habit_by_name(self.driver, 'Read') or tap_text(self.driver, 'Read'))
            self.assertTrue(wait_for_text(self.driver, 'Did you read?', timeout=5))
            self._open_history_editor()
            other_habit_state = component_state_by_id('historyDay_10')
            self.assertTrue(other_habit_state, 'Read history cell state should be observable')
            self.assertNotEqual(
                other_habit_state, changed,
                'Exercise history edit leaked into the public Read fixture',
            )
        finally:
            guard.restore_baseline_state(self.driver)

    def test_yes_no_detail_statistics_change_after_history_entry(self):
        guard = self._open_habit_detail(
            'seeded_habits', 'Exercise', 'Did you exercise today?'
        )
        try:
            before_total = self._numeric_component_value('totalEntriesValue')
            before_best = self._numeric_component_value('bestStreakValue')
            before_score = self._numeric_component_value('overviewScoreValue')
            self.assertGreater(before_total, 0, 'Public Exercise fixture should expose recorded entries')

            self._open_history_editor()
            before_entry = component_state_by_id('historyDay_15')
            self.assertTrue(before_entry)
            self.assertTrue(tap_id(self.driver, 'historyDay_15'), 'Missing-day history cell should be editable')
            after_entry = component_state_by_id('historyDay_15')
            self.assertNotEqual(before_entry, after_entry)
            self.assertTrue(tap_text(self.driver, 'Done'))
            expected_summary = f'{before_total + 1} entries recorded'
            self.assertTrue(wait_for_text(self.driver, expected_summary, timeout=5),
                            'History summary did not increment from its observed baseline')

            restart_app()
            self.assertTrue(tap_habit_by_name(self.driver, 'Exercise') or tap_text(self.driver, 'Exercise'))
            self.assertTrue(wait_for_text(self.driver, 'Did you exercise today?', timeout=5))
            after_total = self._numeric_component_value('totalEntriesValue')
            after_best = self._numeric_component_value('bestStreakValue')
            after_score = self._numeric_component_value('overviewScoreValue')
            self.assertEqual(after_total, before_total + 1,
                             'Total statistics were not derived from the edited history')
            self.assertGreater(after_best, before_best,
                               'Filling the public streak gap did not increase best streak')
            self.assertNotEqual(after_score, before_score,
                                'Score did not react to the persisted entry change')
        finally:
            guard.restore_baseline_state(self.driver)

    def test_show_habit_menu_edit_opens_bound_form(self):
        guard = self._open_habit_detail(
            'seeded_habits', 'Exercise', 'Did you exercise today?'
        )
        try:
            ShowHabitPage.open_edit(self.driver)
            self.assertTrue(
                wait_for_text(self.driver, 'Edit habit', timeout=5),
                'Show-habit menu Edit should open the edit form'
            )
            self.assertTrue(
                wait_for_text(self.driver, 'Exercise', timeout=3),
                'Edit form should be bound to the selected habit name'
            )
            self.assertFalse(
                wait_for_text(self.driver, 'Create habit', timeout=1),
                'Show-habit menu Edit must open the existing-habit editor, not the create form'
            )
            self.assertTrue(tap_id(self.driver, 'nameInput'))
            self.assertTrue(input_text(self.driver, 'nameInput', ''))
            self.assertTrue(input_text(self.driver, 'nameInput', 'Detail Edited Exercise'))
            self.assertTrue(safe_press_back(self.driver))
            self.assertTrue(tap_id(self.driver, 'buttonSave'))
            self.assertTrue(wait_for_text(self.driver, 'Detail Edited Exercise', timeout=5),
                            'Detail Edit did not update the selected habit')
            restart_app()
            self.assertTrue(wait_for_text(self.driver, 'Detail Edited Exercise', timeout=5),
                            'Detail Edit did not persist after relaunch')
            self.assertTrue(wait_for_text(self.driver, 'Read', timeout=3),
                            'Detail Edit removed an unrelated habit')
            self.assertTrue(wait_for_absent(self.driver, 'Exercise', timeout=2),
                            'Detail Edit inserted a new row instead of updating Exercise')
            self.assertTrue(tap_habit_by_name(self.driver, 'Detail Edited Exercise') or
                            tap_text(self.driver, 'Detail Edited Exercise'))
            self.assertTrue(wait_for_text(self.driver, 'Did you exercise today?', timeout=5),
                            'Detail Edit lost the selected habit question')
        finally:
            guard.restore_baseline_state(self.driver)

    def test_numerical_detail_renders_target_progress(self):
        guard = self._open_habit_detail(
            'seeded_habits', 'Walk', 'How many steps today?'
        )
        try:
            for text in ('Step counter', 'Target',
                         'Today: 12000 / 10000 steps', 'Score', 'History',
                         '1 entries recorded'):
                self.assertTrue(
                    wait_for_text(self.driver, text, timeout=3) or
                    scroll_to_text(self.driver, text, max_swipes=6),
                    f'{text} should be visible on the Walk detail page'
                )
            self.assertFalse(
                wait_for_text(self.driver, 'Did you exercise today?', timeout=1),
                'Numerical Walk detail should not render the yes/no Exercise question'
            )
            safe_press_back(self.driver)
            self.assertTrue(tap_habit_by_name(self.driver, 'Walk') or tap_text(self.driver, 'Walk'),
                            'Walk habit should reopen after returning to the list')
            self.assertTrue(wait_for_text(self.driver, 'Today: 12000 / 10000 steps', timeout=5),
                            'Reopened Walk detail should keep the numerical progress scoped to Walk')
        finally:
            guard.restore_baseline_state(self.driver)

    def test_numerical_detail_01_walk_loads_question_and_description(self):
        guard = self._open_habit_detail('seeded_habits', 'Walk', 'How many steps today?')
        try:
            self.assertTrue(wait_for_text(self.driver, 'Step counter', timeout=3))
        finally:
            guard.restore_baseline_state(self.driver)

    def test_numerical_detail_02_renders_target_section(self):
        guard = self._open_habit_detail('seeded_habits', 'Walk', 'How many steps today?')
        try:
            self.assertTrue(
                wait_for_text(self.driver, 'Target', timeout=3) or
                scroll_to_text(self.driver, 'Target', max_swipes=6)
            )
        finally:
            guard.restore_baseline_state(self.driver)

    def test_numerical_detail_03_progress_reflects_entry_and_target(self):
        guard = self._open_habit_detail('seeded_habits', 'Walk', 'How many steps today?')
        try:
            self.assertTrue(
                wait_for_text(self.driver, 'Today: 12000 / 10000 steps', timeout=3) or
                scroll_to_text(self.driver, 'Today: 12000 / 10000 steps', max_swipes=6)
            )
        finally:
            guard.restore_baseline_state(self.driver)

    def test_numerical_detail_04_history_reports_entry_count(self):
        guard = self._open_habit_detail('seeded_habits', 'Walk', 'How many steps today?')
        try:
            self.assertTrue(scroll_to_text(self.driver, '1 entries recorded', max_swipes=6))
        finally:
            guard.restore_baseline_state(self.driver)

    def test_numerical_detail_05_reopen_keeps_walk_scoped_data(self):
        guard = self._open_habit_detail('seeded_habits', 'Walk', 'How many steps today?')
        try:
            self.assertFalse(
                wait_for_text(self.driver, 'Did you exercise today?', timeout=1),
                'Numerical Walk detail should not render the yes/no Exercise question'
            )
            safe_press_back(self.driver)
            self.assertTrue(tap_habit_by_name(self.driver, 'Walk') or tap_text(self.driver, 'Walk'))
            self.assertTrue(wait_for_text(self.driver, 'Today: 12000 / 10000 steps', timeout=5))
        finally:
            guard.restore_baseline_state(self.driver)


class TestNumericalHabitDetailFocused(unittest.TestCase):
    """Five-point numerical-habit oracle sharing one opened detail session."""

    @classmethod
    def setUpClass(cls):
        cls.driver = get_driver()
        cls.guard = StateGuard(baseline_id='seeded_habits', must_restore=True)
        cls.guard.load_baseline_state(cls.driver)
        if not wait_for_text(cls.driver, 'Walk', timeout=10):
            raise AssertionError('Walk should be present in seeded_habits')
        if not (tap_habit_by_name(cls.driver, 'Walk') or tap_text(cls.driver, 'Walk')):
            raise AssertionError('Walk should be tappable from the habit list')
        if not wait_for_text(cls.driver, 'How many steps today?', timeout=5):
            raise AssertionError('Opening Walk should render its stored question')

    @classmethod
    def tearDownClass(cls):
        try:
            cls.guard.restore_baseline_state(cls.driver)
        finally:
            release_driver()

    def test_numerical_detail_01_walk_loads_question_and_description(self):
        self.assertTrue(wait_for_text(self.driver, 'How many steps today?', timeout=2))
        self.assertTrue(wait_for_text(self.driver, 'Step counter', timeout=2) or
                        scroll_to_text(self.driver, 'Step counter', max_swipes=4))

    def test_numerical_detail_02_renders_target_section(self):
        self.assertTrue(wait_for_text(self.driver, 'Target', timeout=2) or
                        scroll_to_text(self.driver, 'Target', max_swipes=4))

    def test_numerical_detail_03_progress_reflects_entry_and_target(self):
        self.assertTrue(wait_for_text(self.driver, 'Today: 12000 / 10000 steps', timeout=2) or
                        scroll_to_text(self.driver, 'Today: 12000 / 10000 steps', max_swipes=4))

    def test_numerical_detail_04_history_reports_entry_count(self):
        self.assertTrue(wait_for_text(self.driver, 'History', timeout=2) or
                        scroll_to_text(self.driver, 'History', max_swipes=4))
        self.assertTrue(wait_for_text(self.driver, '1 entries recorded', timeout=2) or
                        scroll_to_text(self.driver, '1 entries recorded', max_swipes=4))

    def test_numerical_detail_05_reopen_keeps_walk_scoped_data(self):
        self.assertFalse(
            wait_for_text(self.driver, 'Did you exercise today?', timeout=1),
            'Numerical Walk detail should not render the yes/no Exercise question'
        )
        safe_press_back(self.driver)
        self.assertTrue(tap_habit_by_name(self.driver, 'Walk') or tap_text(self.driver, 'Walk'))
        self.assertTrue(wait_for_text(self.driver, 'Today: 12000 / 10000 steps', timeout=5))


if __name__ == "__main__":
    unittest.main()
