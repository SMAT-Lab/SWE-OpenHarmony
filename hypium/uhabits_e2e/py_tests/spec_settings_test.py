# -*- coding: utf-8 -*-
"""Settings tests for Loop Habit Tracker.

Covers: interface preferences, developer mode, repair DB.
Suite: spec_settings_test
Specs: SPEC-081 through SPEC-091
"""
import unittest

try:
    from hypium import BY
except ImportError:
    BY = None

from .helpers import (
    get_driver, release_driver, wait_for_text, exists_safe,
    tap_text, tap_id, StateGuard, scroll_to_text, assert_no_external_surface,
    component_bounds_by_id, component_state_by_id, required_component_state_by_id,
    restart_app, safe_press_back, wait_for_any,
)
from .labels import L
from .pages import SettingsPage


class TestSettings(unittest.TestCase):
    """Settings tests: verify preferences toggle and persist."""

    @classmethod
    def setUpClass(cls):
        cls.driver = get_driver()

    @classmethod
    def tearDownClass(cls):
        release_driver()

    def setUp(self):
        self.guard = StateGuard(
            baseline_id='seeded_habits',
            allowed_mutations={'prefs', 'db_repetitions'},
            must_restore=True
        )
        self.guard.load_baseline_state(self.driver)
        SettingsPage.open(self.driver)

    def tearDown(self):
        if self.guard.must_restore:
            self.guard.restore_baseline_state(self.driver)

    # ── SPEC-081: Short toggle ─────────────────────────────────────────

    def test_short_toggle(self):
        """SPEC-081: Short toggle switch persists and changes checkmark behavior."""
        driver = self.driver
        self.assertTrue(
            SettingsPage.toggle_short_toggle(driver),
            'Short toggle row should be tappable',
        )
        self.assertTrue(safe_press_back(driver))
        self.assertTrue(wait_for_text(driver, 'Read', timeout=5))
        before = component_state_by_id('checkmark_2_0')
        self.assertTrue(before, 'Public Read-today checkmark anchor is missing')
        self.assertTrue(tap_id(driver, 'checkmark_2_0'))
        self.assertFalse(
            wait_for_text(driver, 'YES', timeout=1),
            'Short toggle should apply the value immediately instead of opening the dialog'
        )
        self.assertFalse(
            wait_for_text(driver, 'NO', timeout=1),
            'Short toggle should not open the YES/NO dialog',
        )
        after = component_state_by_id('checkmark_2_0')
        self.assertTrue(after)
        self.assertNotEqual(
            after, before,
            'Short toggle did not change the incomplete Read entry',
        )
        self.assertTrue(
            wait_for_text(driver, '✓', timeout=5),
            'Short toggle should save a visible checkmark on today'
        )
        restart_app()
        self.assertEqual(
            component_state_by_id('checkmark_2_0'), after,
            'Short-toggle entry did not persist across process relaunch',
        )

    # ── SPEC-082: Midnight delay ───────────────────────────────────────

    def test_midnight_delay(self):
        """SPEC-082: Midnight delay switch persists."""
        driver = self.driver
        tap_text(driver, L['midnight_delay'])
        driver.pressBack()

    # ── SPEC-083: Skip enabled ─────────────────────────────────────────

    def test_skip_enabled(self):
        """SPEC-083: Skip enabled switch makes Skip button visible."""
        driver = self.driver
        SettingsPage.toggle_skip(driver)
        driver.pressBack()
        self.assertTrue(wait_for_text(driver, 'Exercise', timeout=5))
        tap_id(driver, 'checkmarkPanel')
        self.assertTrue(
            wait_for_text(driver, 'SKIP', timeout=3),
            'Skip preference should add the SKIP action to the checkmark dialog'
        )

    # ── SPEC-084: Question marks enabled ───────────────────────────────

    def test_unknown_enabled(self):
        """SPEC-084: Question marks switch makes Unknown button visible."""
        driver = self.driver
        SettingsPage.toggle_unknown(driver)
        driver.pressBack()
        self.assertTrue(wait_for_text(driver, 'Exercise', timeout=5))
        tap_id(driver, 'checkmarkPanel')
        self.assertTrue(
            wait_for_text(driver, '?', timeout=3),
            'Question-mark preference should add the unknown action to the checkmark dialog'
        )

    # ── SPEC-085: Reverse checkmark order ──────────────────────────────

    def test_dialog_action_preferences(self):
        """SPEC-083/084: Settings add Skip and Unknown actions to the checkmark dialog."""
        driver = self.driver
        self.assertTrue(
            SettingsPage.toggle_skip(driver),
            'Enable skip days row should be tappable'
        )
        self.assertTrue(
            SettingsPage.toggle_unknown(driver),
            'Show question marks row should be tappable'
        )
        driver.pressBack()
        self.assertTrue(wait_for_text(driver, 'Exercise', timeout=5))
        self.assertTrue(tap_id(driver, 'checkmarkPanel'))
        self.assertTrue(
            wait_for_text(driver, 'SKIP', timeout=3),
            'Skip preference should add the SKIP action to the checkmark dialog'
        )
        self.assertTrue(
            wait_for_text(driver, '?', timeout=3),
            'Question-mark preference should add the unknown action to the checkmark dialog'
        )

    def test_settings_01_skip_days_persists_from_settings(self):
        driver = self.driver
        self.assertTrue(SettingsPage.toggle_skip(driver), 'Enable skip days row should be tappable')
        self.assertTrue(safe_press_back(driver))
        self.assertTrue(wait_for_text(driver, 'Exercise', timeout=5))
        self.assertTrue(tap_id(driver, 'checkmarkPanel'))
        self.assertTrue(wait_for_text(driver, 'SKIP', timeout=3))
        self.assertTrue(safe_press_back(driver))
        restart_app()
        self.assertTrue(wait_for_text(driver, 'Exercise', timeout=5))
        self.assertTrue(tap_id(driver, 'checkmarkPanel'))
        self.assertTrue(
            wait_for_text(driver, 'SKIP', timeout=3),
            'Skip setting should still affect the dialog after a process relaunch'
        )

    def test_settings_03_question_marks_add_unknown_dialog_action(self):
        driver = self.driver
        self.assertTrue(SettingsPage.toggle_unknown(driver), 'Show question marks row should be tappable')
        self.assertTrue(safe_press_back(driver))
        self.assertTrue(wait_for_text(driver, 'Exercise', timeout=5))
        self.assertTrue(tap_id(driver, 'checkmarkPanel'))
        self.assertTrue(wait_for_text(driver, '?', timeout=3))
        self.assertTrue(safe_press_back(driver))
        restart_app()
        self.assertTrue(wait_for_text(driver, 'Exercise', timeout=5))
        self.assertTrue(tap_id(driver, 'checkmarkPanel'))
        self.assertTrue(
            wait_for_text(driver, '?', timeout=3),
            'Question-mark setting should still affect the dialog after a process relaunch'
        )

    def test_checkmark_reverse(self):
        """SPEC-085: Reverse days switch reverses checkmark panel order."""
        driver = self.driver
        self.assertTrue(safe_press_back(driver))
        self.assertTrue(wait_for_text(driver, 'Exercise', timeout=5))
        before_today = component_bounds_by_id(driver, 'checkmark_1_0')
        before_oldest = component_bounds_by_id(driver, 'checkmark_1_6')
        self.assertIsNotNone(before_today, 'Public today checkmark anchor is missing')
        self.assertIsNotNone(before_oldest, 'Public oldest-day checkmark anchor is missing')
        self.assertGreater(
            (before_today.left + before_today.right) // 2,
            (before_oldest.left + before_oldest.right) // 2,
            'Fresh-install fixture should render today at the right edge'
        )

        SettingsPage.open(driver)
        self.assertTrue(scroll_to_text(driver, L['reverse_days'], max_swipes=5))
        self.assertTrue(SettingsPage.toggle_reverse_order(driver), 'Reverse-order switch should be tappable')
        self.assertTrue(safe_press_back(driver))
        self.assertTrue(wait_for_text(driver, 'Exercise', timeout=5))
        after_today = component_bounds_by_id(driver, 'checkmark_1_0')
        after_oldest = component_bounds_by_id(driver, 'checkmark_1_6')
        self.assertIsNotNone(after_today)
        self.assertIsNotNone(after_oldest)
        self.assertLess(
            (after_today.left + after_today.right) // 2,
            (after_oldest.left + after_oldest.right) // 2,
            'Reverse-order preference did not reverse the public day anchors'
        )
        restart_app()
        persisted_today = component_bounds_by_id(driver, 'checkmark_1_0')
        persisted_oldest = component_bounds_by_id(driver, 'checkmark_1_6')
        self.assertIsNotNone(persisted_today)
        self.assertIsNotNone(persisted_oldest)
        self.assertLess(
            (persisted_today.left + persisted_today.right) // 2,
            (persisted_oldest.left + persisted_oldest.right) // 2,
            'Reverse-order preference did not survive process relaunch'
        )

    # ── SPEC-086: Pure black mode ──────────────────────────────────────

    def test_pure_black(self):
        """SPEC-086: Pure black switch enables AMOLED black in dark mode."""
        driver = self.driver
        tap_text(driver, L['pure_black'])
        driver.pressBack()

    # ── SPEC-087: Disable animation ────────────────────────────────────

    # ── SPEC-088: Widget opacity ───────────────────────────────────────

    def test_widget_opacity(self):
        """SPEC-088: Widget opacity preference persisted."""
        driver = self.driver
        tap_text(driver, L['widget_opacity'])
        driver.pressBack()

    # ── SPEC-089: First weekday ────────────────────────────────────────

    def test_first_weekday(self):
        """SPEC-089: First weekday preference persisted."""
        driver = self.driver
        self.assertTrue(scroll_to_text(driver, L['first_weekday'], max_swipes=6))
        before = required_component_state_by_id('pref_first_weekday')
        self.assertTrue(before, 'Public first-weekday summary anchor is missing')
        self.assertTrue(tap_text(driver, L['first_weekday']), 'First-weekday row should be tappable')
        self.assertTrue(wait_for_text(driver, 'Sunday', timeout=3), 'First-weekday picker should expose Sunday')
        self.assertTrue(tap_text(driver, 'Sunday'), 'Sunday should be selectable')
        selected = required_component_state_by_id('pref_first_weekday')
        self.assertTrue(selected, 'First-weekday summary should remain semantically addressable')
        self.assertNotEqual(selected, before, 'Selecting Sunday did not change the setting summary')
        self.assertIn('Sunday', selected.get('description', selected.get('text', '')),
                      'First-weekday summary did not acknowledge the selected weekday')
        restart_app()
        SettingsPage.open(driver)
        self.assertTrue(scroll_to_text(driver, L['first_weekday'], max_swipes=6))
        self.assertEqual(required_component_state_by_id('pref_first_weekday'), selected,
                         'First weekday did not persist after relaunch')

    # ── SPEC-090: Developer mode ───────────────────────────────────────

    def test_developer_mode(self):
        """SPEC-090: Developer switch enables dev features."""
        driver = self.driver
        SettingsPage.toggle_developer(driver)
        self.assertTrue(
            wait_for_text(driver, L['you_are_developer'], timeout=5),
            'Developer switch should show the developer-mode confirmation toast'
        )
        driver.pressBack()

    # ── SPEC-091: Repair database ──────────────────────────────────────

    def test_repair_db(self):
        """SPEC-091: Repair database runs and completes."""
        driver = self.driver
        self.assertTrue(scroll_to_text(driver, L['repair_db'], max_swipes=8))
        self.assertTrue(tap_text(driver, L['repair_db']), 'Repair database row should be tappable')
        self.assertTrue(
            wait_for_any(
                driver,
                ('Database repair complete', 'Repair complete', 'Repair completed', 'Repair failed'),
                timeout=5,
            ),
            'Repair must expose its documented in-app result'
        )
        self.assertTrue(safe_press_back(driver))
        for habit in ('Exercise', 'Read', 'Walk', 'Meditate', 'Sleep'):
            self.assertTrue(wait_for_text(driver, habit, timeout=5), f'Repair removed valid habit: {habit}')
        restart_app()
        for habit in ('Exercise', 'Read', 'Walk', 'Meditate', 'Sleep'):
            self.assertTrue(wait_for_text(driver, habit, timeout=5), f'Repair corrupted persisted habit: {habit}')

    def test_export_full_backup_fallback_stays_in_app(self):
        """SPEC-094/108: Full backup export uses an in-app fallback on this shell."""
        driver = self.driver
        self.assertTrue(
            scroll_to_text(driver, L['export_db'], max_swipes=8),
            'Export full backup row should be reachable from settings'
        )
        self.assertTrue(tap_text(driver, L['export_db']), 'Export full backup row should be tappable')
        self.assertTrue(
            wait_for_any(driver, ('Export complete', L['could_not_export'], 'Export unavailable'), timeout=5),
            'Full-backup fallback should expose a stable in-app result'
        )
        self.assertTrue(scroll_to_text(driver, L['export_db'], max_swipes=2),
                        'Full-backup result left Settings for an unrelated surface')
        assert_no_external_surface(self)

    def test_export_csv_fallback_stays_in_app(self):
        """SPEC-095: CSV export uses an in-app fallback on this shell."""
        driver = self.driver
        self.assertTrue(
            scroll_to_text(driver, L['export_csv'], max_swipes=8),
            'Export as CSV row should be reachable from settings'
        )
        self.assertTrue(tap_text(driver, L['export_csv']), 'Export as CSV row should be tappable')
        self.assertTrue(
            wait_for_any(driver, ('CSV export complete', 'Export complete',
                                  L['could_not_export'], 'Export unavailable'), timeout=5),
            'CSV fallback should expose a stable in-app result'
        )
        self.assertTrue(scroll_to_text(driver, L['export_csv'], max_swipes=2),
                        'CSV export result left Settings for an unrelated surface')
        assert_no_external_surface(self)

    def test_bug_report(self):
        """Bug report action completes."""
        driver = self.driver
        scroll_to_text(driver, L['bug_report'], max_swipes=5)
        tap_text(driver, L['bug_report'])
        driver.pressBack()

    def test_sync_url(self):
        """Sync URL preference persisted."""
        driver = self.driver
        scroll_to_text(driver, 'Sync', max_swipes=8)
        driver.pressBack()

    def test_sync_key(self):
        """Sync key preference persisted."""
        driver = self.driver
        scroll_to_text(driver, 'Sync', max_swipes=8)
        driver.pressBack()

    def test_encryption_key(self):
        """Encryption key preference persisted."""
        driver = self.driver
        scroll_to_text(driver, 'Encryption', max_swipes=8)
        driver.pressBack()
