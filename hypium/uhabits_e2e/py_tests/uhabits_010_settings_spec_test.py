# -*- coding: utf-8 -*-
"""Fine-grained uHabits evaluator wrapper for uhabits_010_settings-spec."""
import importlib
import os
import sys
import unittest

TEST_TARGETS = [
    ('spec_settings', 'TestSettings', 'test_short_toggle'),
    ('spec_settings', 'TestSettings', 'test_settings_01_skip_days_persists_from_settings'),
    ('spec_settings', 'TestSettings', 'test_settings_03_question_marks_add_unknown_dialog_action'),
    ('spec_settings', 'TestSettings', 'test_checkmark_reverse'),
    ('spec_settings', 'TestSettings', 'test_first_weekday'),
    ('spec_settings', 'TestSettings', 'test_repair_db'),
    ('spec_settings', 'TestSettings', 'test_export_full_backup_fallback_stays_in_app'),
    ('spec_settings', 'TestSettings', 'test_export_csv_fallback_stays_in_app'),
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
