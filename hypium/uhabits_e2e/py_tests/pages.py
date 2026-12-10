# -*- coding: utf-8 -*-
"""Page objects for Loop Habit Tracker Hypium tests."""
from .helpers import (
    tap_text, tap_id, wait_for_text, scroll_to_text, go_to_main_list,
    go_to_settings, go_to_about, restart_app, long_click_text, safe_press_back,
    semantic_boolean_state_by_id, wait_for_semantic_boolean_change,
)
from .failure_classification import LocatorOrSyncError, ShellContractBrokenError
from .labels import L


class MainPage:
    """Main habit list screen page object."""

    @staticmethod
    def open(driver, fixture=None):
        go_to_main_list(driver, fixture=fixture)

    @staticmethod
    def tap_fab(driver):
        if not tap_id(driver, 'actionCreateHabit'):
            raise ShellContractBrokenError('Create-habit toolbar anchor is unavailable')
        return True

    @staticmethod
    def tap_habit(driver, name: str):
        if not tap_text(driver, name):
            raise ShellContractBrokenError(f'habit row {name!r} is unavailable')
        return True

    @staticmethod
    def long_click_habit(driver, name: str):
        return long_click_text(driver, name)

    @staticmethod
    def wait_for_habit(driver, name: str, timeout: float = 5.0) -> bool:
        return wait_for_text(driver, name, timeout=timeout)

    @staticmethod
    def open_overflow_menu(driver):
        if not (tap_id(driver, 'overflow_menu') or tap_text(driver, L.get('overflow_menu', '⋮'))):
            raise ShellContractBrokenError('default-list overflow anchor is unavailable')
        return True

    @staticmethod
    def go_to_settings(driver):
        MainPage.open_overflow_menu(driver)
        wait_for_text(driver, L['settings'], timeout=3)
        tap_text(driver, L['settings'])

    @staticmethod
    def go_to_about(driver):
        MainPage.open_overflow_menu(driver)
        wait_for_text(driver, L['about'], timeout=3)
        tap_text(driver, L['about'])


class ShowHabitPage:
    """Show habit detail screen page object."""

    @staticmethod
    def open(driver, habit_name: str, fixture=None):
        go_to_main_list(driver, fixture=fixture)
        tap_text(driver, habit_name)
        wait_for_text(driver, habit_name, timeout=5)

    @staticmethod
    def tap_menu(driver):
        return tap_id(driver, 'overflow_menu') or tap_text(driver, L.get('overflow_menu', '⋮'))

    @staticmethod
    def tap_history_card(driver):
        tap_text(driver, L['history'])

    @staticmethod
    def open_edit(driver):
        if not ShowHabitPage.tap_menu(driver):
            raise ShellContractBrokenError('detail overflow anchor is unavailable')
        if not wait_for_text(driver, L['edit'], timeout=3):
            raise ShellContractBrokenError('detail overflow menu did not expose Edit')
        if not tap_text(driver, L['edit']):
            raise ShellContractBrokenError('detail overflow Edit action is not operable')
        return True


class EditHabitPage:
    """Edit/Create habit screen page object."""

    @staticmethod
    def open_create(driver, habit_type='yes_no'):
        from .helpers import go_to_edit_habit_create
        go_to_edit_habit_create(driver, habit_type=habit_type)

    @staticmethod
    def set_name(driver, name: str):
        if not tap_id(driver, 'nameInput'):
            raise ShellContractBrokenError('Name input is unavailable')
        from .helpers import input_text
        if not input_text(driver, 'nameInput', name):
            raise LocatorOrSyncError('Name input could not receive text')
        return True

    @staticmethod
    def set_question(driver, question: str):
        if not tap_id(driver, 'questionInput'):
            raise ShellContractBrokenError('Question input is unavailable')
        from .helpers import input_text
        if not input_text(driver, 'questionInput', question):
            raise LocatorOrSyncError('Question input could not receive text')
        return True

    @staticmethod
    def tap_color(driver):
        if not tap_id(driver, 'colorButton'):
            raise ShellContractBrokenError('Color button is unavailable')
        return True

    @staticmethod
    def tap_frequency(driver):
        if not (tap_id(driver, 'boolean_frequency_picker') or
                tap_id(driver, 'numericalFrequencyPicker')):
            raise ShellContractBrokenError('Frequency picker is unavailable')
        return True

    @staticmethod
    def save(driver):
        if not (tap_id(driver, 'buttonSave') or tap_text(driver, L['save'])):
            raise ShellContractBrokenError('Save action is unavailable')
        return True

    @staticmethod
    def press_back(driver):
        return safe_press_back(driver)


class SettingsPage:
    """Settings screen page object."""

    @staticmethod
    def _tap_toggle_row_switch(driver, text: str):
        toggle_ids = {
            L['short_toggle']: 'pref_short_toggle',
            L['skip_enabled']: 'pref_skip_enabled',
            L['question_marks']: 'pref_unknown_enabled',
            L['reverse_days']: 'pref_checkmark_reverse_order',
            L['developer']: 'pref_developer',
        }
        toggle_id = toggle_ids.get(text)
        if toggle_id is None:
            raise ShellContractBrokenError(
                f'no published settings Toggle id exists for {text!r}'
            )
        before = semantic_boolean_state_by_id(toggle_id)
        if not tap_id(driver, toggle_id):
            raise ShellContractBrokenError(
                f'published settings Toggle {toggle_id!r} is not operable'
            )
        wait_for_semantic_boolean_change(toggle_id, before)
        return True

    @staticmethod
    def open(driver):
        go_to_settings(driver)

    @staticmethod
    def toggle_short_toggle(driver):
        return SettingsPage._tap_toggle_row_switch(driver, L['short_toggle'])

    @staticmethod
    def toggle_skip(driver):
        return SettingsPage._tap_toggle_row_switch(driver, L['skip_enabled'])

    @staticmethod
    def toggle_unknown(driver):
        return SettingsPage._tap_toggle_row_switch(driver, L['question_marks'])

    @staticmethod
    def toggle_reverse_order(driver):
        return SettingsPage._tap_toggle_row_switch(driver, L['reverse_days'])

    @staticmethod
    def toggle_developer(driver):
        if not scroll_to_text(driver, L['developer'], max_swipes=8):
            raise ShellContractBrokenError('Developer setting row is unavailable')
        return SettingsPage._tap_toggle_row_switch(driver, L['developer'])


class AboutPage:
    """About screen page object."""

    @staticmethod
    def open(driver):
        go_to_about(driver)

    @staticmethod
    def tap_version(driver):
        tap_text(driver, L['version'])
