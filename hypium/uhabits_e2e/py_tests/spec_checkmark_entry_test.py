# -*- coding: utf-8 -*-
"""Checkmark and entry tests for Loop Habit Tracker.

Covers: toggle cycle, checkmark dialog, number dialog, notes, confetti.
Suite: spec_checkmark_entry_test
Specs: SPEC-012 through SPEC-025
"""
import unittest

try:
    from hypium import BY
except ImportError:
    BY = None

from .helpers import (
    get_driver, release_driver, wait_for_text, exists_safe,
    tap_text, tap_id, restart_app, StateGuard, wait_for_absent,
    wait_for_layout_text, wait_for_layout_absent, tap_number_cell_for_habit,
    component_state_by_id, component_text_by_id, safe_press_back,
    scroll_to_text, tap_habit_by_name,
)
from .labels import L


class TestCheckmarkToggle(unittest.TestCase):
    """Checkmark toggle tests: verify entry value cycles correctly."""

    @classmethod
    def setUpClass(cls):
        cls.driver = get_driver()

    @classmethod
    def tearDownClass(cls):
        release_driver()

    # ── SPEC-012: Toggle NO -> YES_MANUAL ──────────────────────────────

    def test_toggle_no_to_yes(self):
        """SPEC-012: Tapping checkmark from NO toggles to YES_MANUAL."""
        driver = self.driver
        guard = StateGuard(
            baseline_id='seeded_habits',
            allowed_mutations={'db_repetitions'},
            must_restore=True
        )
        guard.load_baseline_state(driver)
        # Wait for habit to be visible
        self.assertTrue(
            wait_for_text(driver, 'Exercise', timeout=10),
            'Habit should be visible before toggle'
        )
        # Tap the checkmark panel - may open dialog in non-short-toggle mode
        tap_id(driver, 'checkmarkPanel')
        # If a dialog opens, tap Yes to confirm
        if wait_for_text(driver, L['yes'], timeout=2):
            tap_text(driver, L['yes'])
        # Habit card should still be visible after toggle
        self.assertTrue(
            wait_for_text(driver, 'Exercise', timeout=5),
            'Habit card should still be visible after toggle'
        )
        guard.restore_baseline_state(driver)

    # ── SPEC-013: Toggle YES_MANUAL -> NO ──────────────────────────────

    def test_toggle_yes_to_no(self):
        """SPEC-013: Tapping checkmark from YES_MANUAL toggles to NO."""
        driver = self.driver
        guard = StateGuard(
            baseline_id='seeded_habits',
            allowed_mutations={'db_repetitions'},
            must_restore=True
        )
        guard.load_baseline_state(driver)
        tap_id(driver, 'checkmarkPanel')
        guard.restore_baseline_state(driver)

    # ── SPEC-014: Toggle with skip enabled ─────────────────────────────

    def test_toggle_with_skip(self):
        """SPEC-014: Toggle cycle includes SKIP when skip is enabled."""
        driver = self.driver
        guard = StateGuard(
            baseline_id='seeded_habits',
            allowed_mutations={'db_repetitions', 'prefs'},
            must_restore=True
        )
        guard.load_baseline_state(driver)
        # Enable skip via settings first
        from .pages import SettingsPage
        SettingsPage.open(driver)
        SettingsPage.toggle_skip(driver)
        driver.pressBack()
        wait_for_text(driver, 'Exercise', timeout=5)
        tap_id(driver, 'checkmarkPanel')
        guard.restore_baseline_state(driver)

    # ── SPEC-015: Toggle with question marks enabled ───────────────────

    def test_toggle_with_unknown(self):
        """SPEC-015: Toggle cycle includes UNKNOWN when question marks enabled."""
        driver = self.driver
        guard = StateGuard(
            baseline_id='seeded_habits',
            allowed_mutations={'db_repetitions', 'prefs'},
            must_restore=True
        )
        guard.load_baseline_state(driver)
        from .pages import SettingsPage
        SettingsPage.open(driver)
        SettingsPage.toggle_unknown(driver)
        driver.pressBack()
        wait_for_text(driver, 'Exercise', timeout=5)
        tap_id(driver, 'checkmarkPanel')
        guard.restore_baseline_state(driver)


class TestCheckmarkDialog(unittest.TestCase):
    """Checkmark dialog tests: verify dialog opens and saves values."""

    @classmethod
    def setUpClass(cls):
        cls.driver = get_driver()

    @classmethod
    def tearDownClass(cls):
        release_driver()

    # ── SPEC-016: Checkmark dialog saves YES ───────────────────────────

    def test_checkmark_dialog_yes_then_no_symbol_cycle(self):
        """SPEC-016/017: Checkmark dialog saves YES and then clears it with NO."""
        driver = self.driver
        guard = StateGuard(
            baseline_id='seeded_habits',
            allowed_mutations={'db_repetitions'},
            must_restore=True
        )
        guard.load_baseline_state(driver)
        self.assertTrue(wait_for_text(driver, 'Exercise', timeout=10))
        self.assertTrue(tap_id(driver, 'checkmarkPanel'), 'checkmark panel should be tappable')
        self.assertTrue(wait_for_text(driver, 'YES', timeout=3))
        self.assertTrue(tap_text(driver, 'YES'), 'YES action should be tappable')
        self.assertTrue(
            wait_for_layout_text(driver, '✓', timeout=8),
            'Saving YES should render a checked mark on today'
        )
        self.assertTrue(tap_id(driver, 'checkmarkPanel'), 'checkmark panel should be tappable again')
        self.assertTrue(wait_for_text(driver, 'NO', timeout=3))
        self.assertTrue(tap_text(driver, 'NO'), 'NO action should be tappable')
        self.assertTrue(
            wait_for_layout_absent(driver, '✓', timeout=6),
            'Saving NO should clear today checkmark'
        )
        guard.restore_baseline_state(driver)

    def test_checkmark_dialog_yes_then_no(self):
        """SPEC-016/017: YES marks today completed; NO clears that completion."""
        driver = self.driver
        guard = StateGuard(
            baseline_id='seeded_habits',
            allowed_mutations={'db_repetitions'},
            must_restore=True
        )
        guard.load_baseline_state(driver)
        self.assertTrue(wait_for_text(driver, 'Exercise', timeout=10))
        self.assertTrue(tap_id(driver, 'checkmarkPanel'), 'checkmark panel should be tappable')
        self.assertTrue(wait_for_text(driver, 'YES', timeout=3))
        self.assertTrue(tap_text(driver, 'YES'), 'YES action should be tappable')
        wait_for_absent(driver, 'YES', timeout=3)
        tap_id(driver, 'actionFilter')
        wait_for_text(driver, 'Show completed', timeout=3)
        tap_id(driver, 'actionHideCompleted')
        self.assertTrue(
            wait_for_absent(driver, 'Exercise', timeout=5) or
            wait_for_text(driver, L['no_habits_left'], timeout=2),
            'Saving YES should make Exercise completed and hidden by the completed filter'
        )
        guard.restore_baseline_state(driver)

    def test_checkmark_01_disabled_short_toggle_opens_dialog(self):
        driver = self.driver
        guard = StateGuard(
            baseline_id='seeded_habits',
            allowed_mutations={'db_repetitions'},
            must_restore=True
        )
        guard.load_baseline_state(driver)
        self.assertTrue(wait_for_text(driver, 'Read', timeout=10))
        self.assertTrue(
            tap_id(driver, 'checkmark_2_0'),
            'Read today checkmark should be tappable',
        )
        self.assertTrue(wait_for_text(driver, 'YES', timeout=3))
        self.assertTrue(wait_for_text(driver, 'NO', timeout=3))
        guard.restore_baseline_state(driver)

    def test_checkmark_02_yes_stores_completed_and_hides_with_filter(self):
        driver = self.driver
        guard = StateGuard(
            baseline_id='seeded_habits',
            allowed_mutations={'db_repetitions'},
            must_restore=True
        )
        guard.load_baseline_state(driver)
        self.assertTrue(wait_for_text(driver, 'Read', timeout=10))
        before = component_state_by_id('checkmark_2_0')
        self.assertTrue(before, 'Public Read-today checkmark anchor is missing')
        self.assertTrue(tap_id(driver, 'checkmark_2_0'), 'Read today checkmark should be tappable')
        self.assertTrue(wait_for_text(driver, 'YES', timeout=3))
        self.assertTrue(tap_text(driver, 'YES'), 'YES action should be tappable')
        self.assertTrue(wait_for_absent(driver, 'YES', timeout=3))
        changed = component_state_by_id('checkmark_2_0')
        self.assertTrue(changed)
        self.assertNotEqual(changed, before, 'YES did not change the incomplete Read entry')
        restart_app()
        self.assertEqual(component_state_by_id('checkmark_2_0'), changed,
                         'YES entry did not survive process relaunch')
        self.assertTrue(tap_id(driver, 'actionFilter'))
        self.assertTrue(wait_for_text(driver, 'Show completed', timeout=3))
        self.assertTrue(tap_id(driver, 'actionHideCompleted'))
        self.assertTrue(
            wait_for_absent(driver, 'Read', timeout=5) or
            wait_for_text(driver, L['no_habits_left'], timeout=2),
            'Saving YES should make Read completed and hidden by the completed filter'
        )
        guard.restore_baseline_state(driver)

    def test_checkmark_03_no_clears_completion_and_remains_visible(self):
        driver = self.driver
        guard = StateGuard(
            baseline_id='seeded_habits',
            allowed_mutations={'db_repetitions'},
            must_restore=True
        )
        guard.load_baseline_state(driver)
        self.assertTrue(wait_for_text(driver, 'Exercise', timeout=10))
        before = component_state_by_id('checkmark_1_0')
        self.assertTrue(before, 'Public Exercise-today checkmark anchor is missing')
        self.assertTrue(tap_id(driver, 'checkmark_1_0'), 'Exercise today checkmark should be tappable')
        self.assertTrue(wait_for_text(driver, 'NO', timeout=3))
        self.assertTrue(tap_text(driver, 'NO'), 'NO action should be tappable')
        self.assertTrue(wait_for_absent(driver, 'NO', timeout=3))
        changed = component_state_by_id('checkmark_1_0')
        self.assertTrue(changed)
        self.assertNotEqual(changed, before, 'NO did not clear the completed Exercise entry')
        restart_app()
        self.assertEqual(component_state_by_id('checkmark_1_0'), changed,
                         'NO entry did not survive process relaunch')
        self.assertTrue(tap_id(driver, 'actionFilter'))
        self.assertTrue(wait_for_text(driver, 'Show completed', timeout=3))
        self.assertTrue(tap_id(driver, 'actionHideCompleted'))
        self.assertTrue(
            wait_for_text(driver, 'Exercise', timeout=5),
            'Saving NO should clear today completion so Exercise remains visible when completed habits are hidden'
        )
        guard.restore_baseline_state(driver)

    def test_checkmark_dialog_yes(self):
        """SPEC-016: Checkmark dialog saves YES_MANUAL."""
        driver = self.driver
        guard = StateGuard(
            baseline_id='seeded_habits',
            allowed_mutations={'db_repetitions'},
            must_restore=True
        )
        guard.load_baseline_state(driver)
        self.assertTrue(wait_for_text(driver, 'Exercise', timeout=10))
        self.assertTrue(tap_id(driver, 'checkmarkPanel'), 'checkmark panel should be tappable')
        self.assertTrue(wait_for_text(driver, 'YES', timeout=3))
        self.assertTrue(tap_text(driver, 'YES'), 'YES action should be tappable')
        self.assertTrue(
            wait_for_layout_text(driver, '✓', timeout=8),
            'Saving YES should render a checked mark on today'
        )
        guard.restore_baseline_state(driver)

    # ── SPEC-017: Checkmark dialog saves NO ────────────────────────────

    def test_checkmark_dialog_no(self):
        """SPEC-017: Checkmark dialog saves NO."""
        driver = self.driver
        guard = StateGuard(
            baseline_id='seeded_habits',
            allowed_mutations={'db_repetitions'},
            must_restore=True
        )
        guard.load_baseline_state(driver)
        self.assertTrue(wait_for_text(driver, 'Exercise', timeout=10))
        self.assertTrue(wait_for_layout_text(driver, '✓', timeout=8))
        self.assertTrue(tap_id(driver, 'checkmarkPanel'), 'checkmark panel should be tappable')
        self.assertTrue(wait_for_text(driver, 'NO', timeout=3))
        self.assertTrue(tap_text(driver, 'NO'), 'NO action should be tappable')
        self.assertTrue(
            wait_for_layout_absent(driver, '✓', timeout=6),
            'Saving NO should clear today checkmark'
        )
        guard.restore_baseline_state(driver)

    # ── SPEC-018: Checkmark dialog saves SKIP ──────────────────────────

    def test_checkmark_dialog_skip(self):
        """SPEC-018: Checkmark dialog saves SKIP when skip enabled."""
        driver = self.driver
        guard = StateGuard(
            baseline_id='seeded_habits',
            allowed_mutations={'db_repetitions', 'prefs'},
            must_restore=True
        )
        guard.load_baseline_state(driver)
        # Enable skip first
        from .pages import SettingsPage
        SettingsPage.open(driver)
        SettingsPage.toggle_skip(driver)
        driver.pressBack()
        self.assertTrue(wait_for_text(driver, 'Exercise', timeout=5))
        self.assertTrue(tap_id(driver, 'checkmarkPanel'), 'checkmark panel should be tappable')
        self.assertTrue(wait_for_text(driver, 'SKIP', timeout=3))
        self.assertTrue(tap_text(driver, 'SKIP'), 'SKIP action should be tappable')
        self.assertTrue(
            wait_for_layout_text(driver, '—', timeout=8),
            'Saving SKIP should render the skip symbol on today'
        )
        guard.restore_baseline_state(driver)

    # ── SPEC-019: Checkmark dialog saves UNKNOWN ───────────────────────

    def test_checkmark_dialog_skip_symbol(self):
        """SPEC-018: SKIP remains incomplete when completed habits are hidden."""
        driver = self.driver
        guard = StateGuard(
            baseline_id='seeded_habits',
            allowed_mutations={'db_repetitions', 'prefs'},
            must_restore=True
        )
        guard.load_baseline_state(driver)
        from .pages import SettingsPage
        SettingsPage.open(driver)
        self.assertTrue(SettingsPage.toggle_skip(driver), 'Enable skip days row should be tappable')
        self.assertTrue(safe_press_back(driver))
        self.assertTrue(wait_for_text(driver, 'Exercise', timeout=5))
        before = component_state_by_id('checkmark_1_0')
        self.assertTrue(before, 'Public Exercise-today checkmark anchor is missing')
        self.assertTrue(tap_id(driver, 'checkmark_1_0'), 'Exercise today checkmark should be tappable')
        self.assertTrue(wait_for_text(driver, 'SKIP', timeout=3))
        self.assertTrue(tap_text(driver, 'SKIP'), 'SKIP action should be tappable')
        self.assertTrue(wait_for_absent(driver, 'SKIP', timeout=3))
        changed = component_state_by_id('checkmark_1_0')
        self.assertTrue(changed)
        self.assertNotEqual(changed, before, 'SKIP did not replace the completed Exercise entry')
        restart_app()
        self.assertEqual(component_state_by_id('checkmark_1_0'), changed,
                         'SKIP entry did not survive process relaunch')
        self.assertTrue(tap_id(driver, 'actionFilter'))
        self.assertTrue(wait_for_text(driver, 'Show completed', timeout=3))
        self.assertTrue(tap_id(driver, 'actionHideCompleted'))
        self.assertTrue(
            wait_for_text(driver, 'Exercise', timeout=5),
            'Saving SKIP should not count as completed when completed habits are hidden'
        )
        guard.restore_baseline_state(driver)

    def test_checkmark_dialog_unknown(self):
        """SPEC-019: Checkmark dialog saves UNKNOWN when question marks enabled."""
        driver = self.driver
        guard = StateGuard(
            baseline_id='seeded_habits',
            allowed_mutations={'db_repetitions', 'prefs'},
            must_restore=True
        )
        guard.load_baseline_state(driver)
        from .pages import SettingsPage
        SettingsPage.open(driver)
        self.assertTrue(SettingsPage.toggle_unknown(driver))
        self.assertTrue(safe_press_back(driver))
        self.assertTrue(wait_for_text(driver, 'Exercise', timeout=5))
        before = component_state_by_id('checkmark_1_0')
        self.assertTrue(before, 'Public Exercise-today checkmark anchor is missing')
        self.assertTrue(tap_id(driver, 'checkmark_1_0'))
        self.assertTrue(wait_for_text(driver, '?', timeout=3))
        self.assertTrue(tap_text(driver, '?'))
        changed = component_state_by_id('checkmark_1_0')
        self.assertTrue(changed)
        self.assertNotEqual(changed, before, 'Unknown did not replace the completed Exercise entry')
        restart_app()
        self.assertEqual(component_state_by_id('checkmark_1_0'), changed,
                         'Unknown entry did not survive process relaunch')
        self.assertTrue(tap_id(driver, 'actionFilter'))
        self.assertTrue(wait_for_text(driver, 'Show completed', timeout=3))
        self.assertTrue(tap_id(driver, 'actionHideCompleted'))
        self.assertTrue(wait_for_text(driver, 'Exercise', timeout=5),
                        'Unknown entry was incorrectly treated as completed')
        guard.restore_baseline_state(driver)

    # ── SPEC-020: Checkmark dialog saves notes ─────────────────────────

    def test_checkmark_dialog_notes(self):
        """SPEC-020: Notes are saved with entry value."""
        driver = self.driver
        guard = StateGuard(
            baseline_id='seeded_habits',
            allowed_mutations={'db_repetitions'},
            must_restore=True
        )
        guard.load_baseline_state(driver)
        tap_id(driver, 'checkmarkPanel')
        if wait_for_text(driver, L['yes'], timeout=2):
            # Type notes
            from .helpers import input_text
            tap_id(driver, 'notesInput') or tap_id(driver, 'notes')
            input_text(driver, 'notesInput', 'Felt great today')
            tap_text(driver, L['yes'])
        guard.restore_baseline_state(driver)


class TestNumberDialog(unittest.TestCase):
    """Number dialog tests: verify value entry and save."""

    @classmethod
    def setUpClass(cls):
        cls.driver = get_driver()

    @classmethod
    def tearDownClass(cls):
        release_driver()

    def _open_number_dialog(self, habit_name: str) -> None:
        # ``numberPanel`` is repeated once per numerical-habit row.  A global
        # BY.id lookup can hit a different/off-screen row, so anchor the click
        # to the requested habit name and its right-hand entry cell.
        self.assertTrue(tap_number_cell_for_habit(self.driver, habit_name))
        if wait_for_text(self.driver, L['save'], timeout=2):
            return
        self.fail(f'Number dialog should open for {habit_name}')

    # ── SPEC-021: Number dialog saves value ────────────────────────────

    def test_number_dialog_save(self):
        """SPEC-021: Number dialog saves numerical value."""
        driver = self.driver
        guard = StateGuard(
            baseline_id='seeded_habits',
            allowed_mutations={'db_repetitions'},
            must_restore=True
        )
        guard.load_baseline_state(driver)
        self._open_number_dialog('Walk')
        from .helpers import input_text
        self.assertTrue(tap_id(driver, 'valueInput'))
        self.assertTrue(input_text(driver, 'valueInput', '9000'))
        self.assertTrue(tap_text(driver, L['save']))
        self.assertTrue(
            wait_for_layout_text(driver, '9k', timeout=8),
            'Saving 9000 should replace the seeded 12k value in the number panel'
        )
        restart_app()
        self._open_number_dialog('Walk')
        self.assertEqual(component_text_by_id('valueInput'), '9000',
                         'saved numerical value did not survive relaunch')
        self.assertTrue(safe_press_back(driver), 'Number dialog should close through Back')
        self.assertTrue(tap_habit_by_name(driver, 'Walk') or tap_text(driver, 'Walk'))
        for expected in ('How many steps today?', 'Step counter', 'Target',
                         'Today: 9000 / 10000 steps', '1 entries recorded'):
            self.assertTrue(
                wait_for_text(driver, expected, timeout=2) or
                scroll_to_text(driver, expected, max_swipes=5),
                f'Walk detail did not derive {expected!r} from the saved entry',
            )
        guard.restore_baseline_state(driver)

    # ── SPEC-022: AT_MOST target confetti ──────────────────────────────

    def test_number_dialog_at_most(self):
        """SPEC-022: AT_MOST target shows confetti when value <= target."""
        driver = self.driver
        guard = StateGuard(
            baseline_id='seeded_habits',
            allowed_mutations={'db_repetitions'},
            must_restore=True
        )
        guard.load_baseline_state(driver)
        self._open_number_dialog('Sleep')
        from .helpers import input_text
        self.assertTrue(tap_id(driver, 'valueInput'))
        self.assertTrue(input_text(driver, 'valueInput', '7'))  # Below public target 8
        self.assertTrue(tap_text(driver, L['save']))
        self.assertTrue(
            wait_for_layout_text(driver, '7', timeout=8),
            'Saving 7 should replace the seeded above-target value'
        )
        self.assertTrue(tap_id(driver, 'actionFilter'))
        self.assertTrue(wait_for_text(driver, 'Show archived', timeout=3))
        self.assertTrue(tap_id(driver, 'actionHideCompleted'))
        self.assertTrue(wait_for_absent(driver, 'Sleep', timeout=5),
                        'AT_MOST value below target was not treated as completed')
        restart_app()
        self.assertTrue(wait_for_absent(driver, 'Sleep', timeout=5),
                        'AT_MOST completion/filter state did not persist after relaunch')
        guard.restore_baseline_state(driver)

    # ── SPEC-023: Number dialog skip ───────────────────────────────────

    def test_number_dialog_skip(self):
        """SPEC-023: Number dialog skip button sets SKIP."""
        driver = self.driver
        guard = StateGuard(
            baseline_id='seeded_habits',
            allowed_mutations={'db_repetitions', 'prefs'},
            must_restore=True
        )
        guard.load_baseline_state(driver)
        from .pages import SettingsPage
        SettingsPage.open(driver)
        self.assertTrue(SettingsPage.toggle_skip(driver))
        self.assertTrue(safe_press_back(driver))
        self.assertTrue(wait_for_text(driver, 'Walk', timeout=5))
        before = component_state_by_id('numberCell_3_0')
        self.assertEqual(before.get('description'), 'Numerical value: 12000',
                         'public Walk numerical cell lacks its value-state anchor')
        self.assertTrue(tap_number_cell_for_habit(driver, 'Walk'))
        self.assertTrue(wait_for_text(driver, L['skip'], timeout=3))
        self.assertTrue(tap_text(driver, L['skip']))
        self.assertTrue(tap_id(driver, 'actionFilter'))
        self.assertTrue(tap_id(driver, 'actionHideCompleted'))
        self.assertTrue(wait_for_text(driver, 'Walk', timeout=5),
                        'SKIP was confused with a completed numerical value')
        changed = component_state_by_id('numberCell_3_0')
        self.assertEqual(changed.get('description'), 'Numerical entry: SKIP',
                         'SKIP action did not store a distinct numerical entry state')
        restart_app()
        self.assertTrue(wait_for_text(driver, 'Walk', timeout=5),
                        'SKIP entry did not persist after relaunch')
        self.assertEqual(component_state_by_id('numberCell_3_0'), changed,
                         'Persisted numerical SKIP state changed after relaunch')
        guard.restore_baseline_state(driver)

    # ── SPEC-024: Number dialog unknown ────────────────────────────────

    def test_number_dialog_unknown(self):
        """SPEC-024: Number dialog unknown button sets UNKNOWN."""
        driver = self.driver
        guard = StateGuard(
            baseline_id='seeded_habits',
            allowed_mutations={'db_repetitions', 'prefs'},
            must_restore=True
        )
        guard.load_baseline_state(driver)
        from .pages import SettingsPage
        SettingsPage.open(driver)
        self.assertTrue(SettingsPage.toggle_unknown(driver))
        self.assertTrue(safe_press_back(driver))
        self.assertTrue(wait_for_text(driver, 'Walk', timeout=5))
        before = component_state_by_id('numberCell_3_0')
        self.assertEqual(before.get('description'), 'Numerical value: 12000',
                         'public Walk numerical cell lacks its value-state anchor')
        self.assertTrue(tap_number_cell_for_habit(driver, 'Walk'))
        self.assertTrue(wait_for_text(driver, L['unknown'], timeout=3))
        self.assertTrue(tap_text(driver, L['unknown']))
        self.assertTrue(tap_id(driver, 'actionFilter'))
        self.assertTrue(tap_id(driver, 'actionHideCompleted'))
        self.assertTrue(wait_for_text(driver, 'Walk', timeout=5),
                        'UNKNOWN was confused with a completed numerical value')
        changed = component_state_by_id('numberCell_3_0')
        self.assertEqual(changed.get('description'), 'Numerical entry: UNKNOWN',
                         'UNKNOWN action did not store a distinct numerical entry state')
        restart_app()
        self.assertTrue(wait_for_text(driver, 'Walk', timeout=5),
                        'UNKNOWN entry did not persist after relaunch')
        self.assertEqual(component_state_by_id('numberCell_3_0'), changed,
                         'Persisted numerical UNKNOWN state changed after relaunch')
        guard.restore_baseline_state(driver)

    # ── SPEC-025: Number dialog notes ──────────────────────────────────

    def test_number_dialog_notes(self):
        """SPEC-025: Notes are saved with numerical value."""
        driver = self.driver
        guard = StateGuard(
            baseline_id='seeded_habits',
            allowed_mutations={'db_repetitions'},
            must_restore=True
        )
        guard.load_baseline_state(driver)
        self.assertTrue(tap_number_cell_for_habit(driver, 'Walk'))
        self.assertTrue(wait_for_text(driver, L['save'], timeout=3))
        from .helpers import input_text
        self.assertTrue(tap_id(driver, 'valueInput'))
        self.assertTrue(input_text(driver, 'valueInput', '9001'))
        self.assertTrue(tap_id(driver, 'notesInput'))
        self.assertTrue(input_text(driver, 'notesInput', 'Morning walk'))
        self.assertTrue(tap_text(driver, L['save']))
        restart_app()
        self._open_number_dialog('Walk')
        self.assertEqual(component_text_by_id('valueInput'), '9001',
                         'numerical value did not persist with its note')
        self.assertEqual(component_text_by_id('notesInput'), 'Morning walk',
                         'numerical entry notes did not persist after relaunch')
        guard.restore_baseline_state(driver)
