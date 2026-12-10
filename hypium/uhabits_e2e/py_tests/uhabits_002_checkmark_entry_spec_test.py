# -*- coding: utf-8 -*-
"""Fine-grained uHabits evaluator wrapper for uhabits_002_checkmark-entry-spec."""
import importlib
import os
import sys
import unittest

TEST_TARGETS = [
    ('spec_checkmark_entry', 'TestCheckmarkDialog', 'test_checkmark_01_disabled_short_toggle_opens_dialog'),
    ('spec_checkmark_entry', 'TestCheckmarkDialog', 'test_checkmark_02_yes_stores_completed_and_hides_with_filter'),
    ('spec_checkmark_entry', 'TestCheckmarkDialog', 'test_checkmark_03_no_clears_completion_and_remains_visible'),
    ('spec_checkmark_entry', 'TestCheckmarkDialog', 'test_checkmark_dialog_skip_symbol'),
    ('spec_checkmark_entry', 'TestCheckmarkDialog', 'test_checkmark_dialog_unknown'),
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
