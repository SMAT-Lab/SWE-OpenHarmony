# -*- coding: utf-8 -*-
import unittest

from .helpers import (
    assert_texts_present,
    font_size_stop_labels,
    get_driver,
    restart_app,
    seed_fixture,
    tap_changes_public_layout,
    tap_font_size_stop,
    tap_text,
    tap_text_edge,
    wait_for_font_size_stop_selected,
    wait_for_text,
)
from .labels import L


class ManualInteractionRegressionBusinessBehavior(unittest.TestCase):
    def setUp(self):
        self.driver = get_driver()

    def test_onboarding_next_full_hit_area_advances(self):
        # Specs: SPEC-0031 | CIDs: ONB-002
        # Manual bug backfill: the visible Next control must respond across its
        # tappable row, not only on the glyph center.
        seed_fixture('onboarding_preferences')
        assert_texts_present(self, self.driver, [L['onboarding_title'], L['next']])
        self.assertTrue(tap_text_edge(self.driver, L['next'], horizontal='right'), 'Next edge tap should be targetable')
        self.assertTrue(wait_for_text(self.driver, L['privacy_title'], timeout=5), 'Next edge tap must advance to privacy step')
        self.assertTrue(tap_text_edge(self.driver, L['next'], horizontal='left'), 'Second Next edge tap should be targetable')
        self.assertTrue(wait_for_text(self.driver, L['first_account_title'], timeout=5), 'Next edge tap must advance to first-account step')

    def test_onboarding_font_size_real_control_selects_exact_stop(self):
        # Specs: SPEC-0317 | CIDs: PRF-146
        # Manual bug backfill: changing font size must set the selected stop,
        # not cycle by one regardless of where the user acts.
        seed_fixture('onboarding_preferences')
        assert_texts_present(self, self.driver, [L['onboarding_title'], L['font_size']])
        for stop_index, stop_label in ((3, 'Extra large'), (0, 'Small'), (2, 'Large')):
            tap_font_size_stop(self.driver, stop_index)
            self.assertTrue(
                wait_for_font_size_stop_selected(stop_index, timeout=4),
                f'stop {stop_index} should expose selected state for {stop_label}',
            )
            for other_index, other_label in enumerate(font_size_stop_labels()):
                if other_index == stop_index:
                    continue
                self.assertFalse(
                    wait_for_font_size_stop_selected(other_index, timeout=0.4),
                    f'{other_label} should not remain selected after choosing {stop_label}',
                )
        tap_text(self.driver, L['next'])
        self.assertTrue(wait_for_text(self.driver, L['privacy_title'], timeout=5), 'font-size interaction must not break onboarding navigation')

    def test_settings_font_size_real_control_selects_exact_stop(self):
        seed_fixture('settings_defaults')
        self.assertTrue(tap_text(self.driver, L['user_interface']), 'User interface should be tappable')
        assert_texts_present(self, self.driver, ['User interface settings', L['font_size']])
        tap_font_size_stop(self.driver, 3)
        self.assertTrue(
            wait_for_font_size_stop_selected(3, timeout=4),
            'settings stop 3 should expose the selected extra-large state',
        )
        restart_app(surface='settings')
        self.assertTrue(tap_text(self.driver, L['user_interface']), 'User interface should remain reachable after relaunch')
        self.assertTrue(
            wait_for_font_size_stop_selected(3, timeout=4),
            'settings font size should persist through the selected extra-large state after relaunch',
        )

    def test_onboarding_theme_picker_toggles_local_state(self):
        # Specs: SPEC-0316 | CIDs: PRF-145
        seed_fixture('onboarding_preferences')
        assert_texts_present(self, self.driver, [L['onboarding_title'], L['theme'], L['next']])
        self.assertFalse(wait_for_text(self.driver, 'Dark', timeout=0.8), 'theme picker should start closed')
        self.assertTrue(tap_changes_public_layout(self.driver, L['theme']), 'theme row should open the local picker')
        assert_texts_present(self, self.driver, ['System default', 'Light', 'Dark'])
        self.assertTrue(tap_changes_public_layout(self.driver, 'Dark'), 'Dark selection should change public theme state')
        self.assertTrue(wait_for_text(self.driver, 'Dark', timeout=4), 'selected theme should become the visible summary')
        self.assertFalse(wait_for_text(self.driver, 'Light', timeout=0.8), 'theme picker should close after selecting Dark')
        self.assertFalse(wait_for_text(self.driver, 'System default', timeout=0.8),
                         'closed picker should not leave the previous option visible')
        self.assertTrue(tap_text(self.driver, L['next']), 'Next should remain tappable after theme interaction')
        self.assertTrue(wait_for_text(self.driver, L['privacy_title'], timeout=5),
                        'theme interaction must not break onboarding navigation')

    def test_theme_picker_01_preferences_page_starts_closed(self):
        seed_fixture('onboarding_preferences')
        assert_texts_present(self, self.driver, [L['onboarding_title'], L['theme']])
        self.assertFalse(wait_for_text(self.driver, L['theme_picker_system'], timeout=0.8),
                         'theme picker should start closed')

    def test_theme_picker_02_theme_tap_opens_system_default_picker(self):
        seed_fixture('onboarding_preferences')
        assert_texts_present(self, self.driver, [L['onboarding_title'], L['theme']])
        self.assertTrue(tap_text(self.driver, L['theme']), 'theme value row should be tappable')
        self.assertTrue(wait_for_text(self.driver, L['theme_picker_system'], timeout=4),
                        'theme row should open the local picker state')

    def test_theme_picker_03_second_theme_tap_closes_picker(self):
        seed_fixture('onboarding_preferences')
        self.assertTrue(tap_text(self.driver, L['theme']), 'theme value row should be tappable')
        self.assertTrue(wait_for_text(self.driver, L['theme_picker_system'], timeout=4),
                        'theme row should open the local picker state')
        self.assertTrue(tap_text(self.driver, L['theme']), 'theme value row should be tappable while picker is open')
        self.assertFalse(wait_for_text(self.driver, L['theme_picker_system'], timeout=0.8),
                         'second theme tap should close the local picker state')

    def test_theme_picker_04_next_still_advances_after_picker_use(self):
        seed_fixture('onboarding_preferences')
        self.assertTrue(tap_text(self.driver, L['theme']), 'theme value row should be tappable')
        self.assertTrue(wait_for_text(self.driver, L['theme_picker_system'], timeout=4),
                        'theme row should open the local picker state')
        self.assertTrue(tap_text(self.driver, L['next']), 'Next should remain tappable after theme interaction')
        self.assertTrue(wait_for_text(self.driver, L['privacy_title'], timeout=5),
                        'theme interaction must not break onboarding navigation')

    def test_theme_picker_05_closed_picker_does_not_leave_stray_option(self):
        seed_fixture('onboarding_preferences')
        self.assertTrue(tap_text(self.driver, L['theme']), 'theme value row should be tappable')
        self.assertTrue(wait_for_text(self.driver, L['theme_picker_system'], timeout=4),
                        'theme row should open the local picker state')
        self.assertTrue(tap_text(self.driver, L['theme']), 'theme value row should be tappable while picker is open')
        self.assertFalse(wait_for_text(self.driver, L['theme_picker_system'], timeout=0.8),
                         'closed picker should not leave a stray option row')
