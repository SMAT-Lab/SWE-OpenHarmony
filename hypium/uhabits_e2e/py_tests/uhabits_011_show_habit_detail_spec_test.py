# -*- coding: utf-8 -*-
"""Fine-grained uHabits evaluator wrapper for uhabits_011_show-habit-detail-spec."""
import importlib
import os
import sys
import unittest

TEST_TARGETS = [
    ('spec_show_habit', 'TestShowHabitDetail', 'test_yes_no_detail_01_loads_stored_question'),
    ('spec_show_habit', 'TestShowHabitDetail', 'test_yes_no_detail_statistics_change_after_history_entry'),
    ('spec_show_habit', 'TestShowHabitDetail', 'test_yes_no_detail_05_other_habit_does_not_reuse_exercise_data'),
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
