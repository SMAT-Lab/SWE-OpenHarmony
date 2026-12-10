# -*- coding: utf-8 -*-
"""Navigation helpers for My Expenses public tests."""
from .helpers import seed_fixture, scroll_to_text, tap_text, wait_for_text
from .labels import L


def go_to_empty_home(driver):
    seed_fixture('empty_home')
    wait_for_text(driver, L['empty_home'])


def open_more_sheet(driver):
    go_to_empty_home(driver)
    tap_text(driver, L['more_tab'])
    wait_for_text(driver, L['settings'])


def go_to_settings(driver):
    open_more_sheet(driver)
    tap_text(driver, L['settings'])
    wait_for_text(driver, L['settings'])


def go_to_transactions_home(driver, fixture='transaction_crud'):
    seed_fixture(fixture)
    wait_for_text(driver, L['transactions_tab'])
    tap_text(driver, L['transactions_tab'])


def go_to_disabled_feature(driver, label):
    go_to_settings(driver)
    scroll_to_text(driver, label, max_swipes=8)
    tap_text(driver, label)
