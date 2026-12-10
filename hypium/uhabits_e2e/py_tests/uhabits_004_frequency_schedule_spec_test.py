# -*- coding: utf-8 -*-
"""Canonical wrapper for uhabits_004_frequency-schedule-spec."""
import importlib
import os
import sys
import unittest


TEST_TARGETS = [
    ('spec_frequency_schedule', 'FrequencyScheduleBusinessBehavior', 'test_frequency_01_create_form_keeps_entered_name'),
    ('spec_frequency_schedule', 'FrequencyScheduleBusinessBehavior', 'test_frequency_02_weekly_option_updates_form_summary'),
    ('spec_frequency_schedule', 'FrequencyScheduleBusinessBehavior', 'test_frequency_03_saving_adds_habit_to_main_list'),
    ('spec_frequency_schedule', 'FrequencyScheduleBusinessBehavior', 'test_frequency_04_saved_detail_renders_weekly_schedule'),
    ('spec_frequency_schedule', 'FrequencyScheduleBusinessBehavior', 'test_frequency_05_schedule_is_scoped_after_reopen'),
    ('spec_frequency_schedule', 'FrequencyScheduleBusinessBehavior', 'test_frequency_06_invalid_custom_normalizes_to_every_day'),
]


def _prepare_paths():
    this_dir = os.path.dirname(os.path.abspath(__file__))
    package_root = os.path.dirname(this_dir)
    if package_root not in sys.path:
        sys.path.insert(0, package_root)


def _import_module(module_name):
    _prepare_paths()
    target = module_name + "_test"
    if __package__:
        return importlib.import_module("." + target, __package__)
    return importlib.import_module("py_tests." + target)


def load_tests(loader, tests, pattern):
    suite = unittest.TestSuite()
    for module_name, class_name, method_name in TEST_TARGETS:
        module = _import_module(module_name)
        suite.addTest(getattr(module, class_name)(method_name))
    return suite

if __name__ == "__main__":
    try:
        from . import run_specs
    except ImportError:
        import run_specs

    selected_suite = load_tests(unittest.TestLoader(), unittest.TestSuite(), None)
    raise SystemExit(run_specs._run_suite(selected_suite, verbosity=2))
