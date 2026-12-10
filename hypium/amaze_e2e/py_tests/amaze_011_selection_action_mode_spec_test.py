# Spec-level Hypium wrapper for amaze_011_selection_action_mode_spec.
import importlib
import os
import sys
import unittest

TEST_TARGETS = [
    ('spec_amaze_focused_behavior_test', 'AmazeFocusedBehavior', 'test_selection_long_press_enters_one_selected'),
    ('spec_amaze_focused_behavior_test', 'AmazeFocusedBehavior', 'test_select_all_updates_selection_count_and_names'),
    ('spec_amaze_focused_behavior_test', 'AmazeFocusedBehavior', 'test_selection_criteria_folders_filters_to_folder_count'),
    ('spec_round14_row_overflow_test', 'Round14RowOverflowRegression', 'test_copy_stages_paste_without_changing_root_list'),
    ('spec_round14_row_overflow_test', 'Round14RowOverflowRegression', 'test_cut_then_paste_returns_to_root_with_operation_status'),
]


def _prepare_paths():
    this_dir = os.path.dirname(os.path.abspath(__file__))
    package_root = os.path.dirname(this_dir)
    if package_root not in sys.path:
        sys.path.insert(0, package_root)


def _import_module(module_name):
    _prepare_paths()
    if __package__:
        return importlib.import_module("." + module_name, __package__)
    return importlib.import_module("py_tests." + module_name)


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
