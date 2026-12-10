# Auto-generated spec-level Hypium wrapper.
import importlib
import os
import sys
import unittest

TEST_TARGETS = [
    ('spec_feed_list_test', 'FeedListBusinessBehavior', 'test_feed_edit_path_opens_editor_or_selection'),
    ('spec_feed_list_test', 'FeedListBusinessBehavior', 'test_feed044_delete_feed_dialog'),
    ('spec_feed_list_test', 'FeedListBusinessBehavior', 'test_deleted_feed_articles_are_removed_from_search_results'),
    ('spec_feed_list_test', 'FeedListBusinessBehavior', 'test_deleted_feed_saved_view_keeps_only_other_feed_articles'),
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
