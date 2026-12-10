# Auto-generated workflow-level Hypium wrapper.
import importlib
import os
import sys
import unittest

TEST_TARGETS = [
    ('spec_atomic_interaction_business_test', 'AtomicInteractionBusinessBehavior', 'test_transfer_tags_sort_04_remap_updates_selected_rows'),
    ('spec_atomic_interaction_business_test', 'AtomicInteractionBusinessBehavior', 'test_transfer_tags_sort_06_tags_and_sort_are_distinct_local_metadata_surfaces'),
    ('spec_atomic_interaction_business_test', 'AtomicInteractionBusinessBehavior', 'test_transfer_tags_sort_07_linked_transfer_pair_persists_after_relaunch'),
    ('spec_atomic_interaction_business_test', 'AtomicInteractionBusinessBehavior', 'test_transfer_tags_sort_08_reimbursable_tag_assignment_persists_after_relaunch'),
    ('spec_atomic_interaction_business_test', 'AtomicInteractionBusinessBehavior', 'test_transfer_tags_sort_09_date_sort_context_persists_after_relaunch'),
]

def _prepare_paths():
    this_dir = os.path.dirname(os.path.abspath(__file__))
    package_root = os.path.dirname(this_dir)
    top_root = os.path.dirname(package_root)
    for path in (top_root, package_root, this_dir):
        if path not in sys.path:
            sys.path.insert(0, path)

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
