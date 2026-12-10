# -*- coding: utf-8 -*-
"""Fine-grained uHabits evaluator wrapper for uhabits_001_archive-color-spec."""
import importlib
import os
import sys
import unittest

TEST_TARGETS = [
    ('spec_archive_color_test', 'TestArchiveColor', 'test_archive_01_selection_updates_state_and_exits_selection_mode'),
    ('spec_archive_color_test', 'TestArchiveColor', 'test_archive_02_long_click_enters_selection_mode'),
    ('spec_archive_color_test', 'TestArchiveColor', 'test_archive_03_unarchive_restores_active_visible_habit'),
]


def _prepare_paths():
    this_dir = os.path.dirname(os.path.abspath(__file__))
    package_root = os.path.dirname(this_dir)
    if package_root not in sys.path:
        sys.path.insert(0, package_root)


def _import_module(module_name):
    _prepare_paths()
    target = module_name if module_name.endswith("_test") else module_name + "_test"
    if __package__:
        return importlib.import_module("." + target, __package__)
    return importlib.import_module("py_tests." + target)


def load_tests(loader, tests, pattern):
    suite = unittest.TestSuite()
    for module_name, class_name, method_name in TEST_TARGETS:
        module = _import_module(module_name)
        case_cls = getattr(module, class_name)
        suite.addTest(case_cls(method_name))
    return suite


if __name__ == "__main__":
    try:
        from . import run_specs
    except ImportError:
        import run_specs

    selected_suite = load_tests(unittest.TestLoader(), unittest.TestSuite(), None)
    raise SystemExit(run_specs._run_suite(selected_suite, verbosity=2))
