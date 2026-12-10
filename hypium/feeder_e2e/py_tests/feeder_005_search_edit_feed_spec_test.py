# -*- coding: utf-8 -*-
"""Spec-level wrapper for feeder_005_search-edit-feed-spec."""
import importlib
import os
import sys
import unittest

TEST_TARGETS = [
    ('spec_search_edit_feed_test', 'SearchEditFeedBusinessBehavior', 'test_search_edit_01_fixture_url_can_be_entered'),
    ('spec_search_edit_feed_test', 'SearchEditFeedBusinessBehavior', 'test_search_edit_02_search_renders_discovered_feed'),
    ('spec_search_edit_feed_test', 'SearchEditFeedBusinessBehavior', 'test_search_edit_04_edit_feed_carries_discovered_data'),
    ('spec_search_edit_feed_test', 'SearchEditFeedBusinessBehavior', 'test_srch004_error_add_anyway_opens_edit_feed'),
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
    package = __package__ or 'py_tests'
    return importlib.import_module(f'.{module_name}', package)


def load_tests(loader, tests, pattern):
    suite = unittest.TestSuite()
    for module_name, class_name, method_name in TEST_TARGETS:
        cls = getattr(_import_module(module_name), class_name)
        suite.addTest(cls(method_name))
    return suite


if __name__ == "__main__":
    try:
        from . import run_specs
    except ImportError:
        import run_specs

    selected_suite = load_tests(unittest.TestLoader(), unittest.TestSuite(), None)
    raise SystemExit(run_specs._run_suite(selected_suite, verbosity=2))
