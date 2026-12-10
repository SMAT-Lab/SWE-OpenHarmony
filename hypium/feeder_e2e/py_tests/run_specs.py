#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Spec-level Hypium runner for Feeder."""
import argparse
import importlib
import os
import sys
import unittest

try:
    from .failure_classification import classify_exception
except ImportError:
    from failure_classification import classify_exception


DEFAULT_MODULES = [
    'feeder_001_article_reader_spec_test',
    'feeder_004_feed_list_spec_test',
    'feeder_005_search_edit_feed_spec_test',
    'feeder_006_feed_search_spec_test',
    'feeder_007_adjacent_read_actions_spec_test',
    'feeder_008_article_read_state_spec_test',
    'feeder_009_read_state_actions_spec_test',
    'feeder_010_filter_controls_spec_test',
    'feeder_011_article_view_state_spec_test',
    'feeder_012_feed_item_context_spec_test',
]
SUITE_CLASS_MARKERS = {
    "ui_state": "UiState",
    "transition": "Transition",
    "navigation_behavior": "NavigationBehavior",
    "business_behavior": "BusinessBehavior",
}


def prepare_paths():
    this_dir = os.path.dirname(os.path.abspath(__file__))
    package_root = os.path.dirname(this_dir)
    top_root = os.path.dirname(package_root)
    for path in (top_root, package_root, this_dir):
        if path not in sys.path:
            sys.path.insert(0, path)
    return this_dir


def _common_runner():
    prepare_paths()
    from common import unittest_runner
    return unittest_runner


def _import_module(module_name):
    if __package__:
        return importlib.import_module("." + module_name, __package__)
    return importlib.import_module("py_tests." + module_name)


def _run_suite(suite, verbosity):
    unittest_runner = _common_runner()
    sidecar_writer = unittest_runner.sidecar_writer_for_suite(suite)
    return unittest_runner.run_suite(
        suite,
        verbosity=verbosity,
        resultclass=unittest_runner.StructuredTextTestResult,
        failure_classifier=classify_exception,
        sidecar_writer=sidecar_writer,
    )


def run_named_specs(spec_names, verbosity=2):
    unittest_runner = _common_runner()
    return unittest_runner.run_named_specs(
        spec_names,
        verbosity=verbosity,
        prepare_paths=prepare_paths,
        import_module=_import_module,
        suite_class_markers=SUITE_CLASS_MARKERS,
        resultclass=unittest_runner.StructuredTextTestResult,
        failure_classifier=classify_exception,
    )


def discover_and_run(suite_filter="all", verbosity=2):
    unittest_runner = _common_runner()
    return unittest_runner.discover_and_run(
        DEFAULT_MODULES,
        suite_filter=suite_filter,
        verbosity=verbosity,
        prepare_paths=prepare_paths,
        import_module=_import_module,
        suite_class_markers=SUITE_CLASS_MARKERS,
        resultclass=unittest_runner.StructuredTextTestResult,
        failure_classifier=classify_exception,
    )


def main():
    parser = argparse.ArgumentParser(description="Run Hypium spec modules")
    parser.add_argument("specs", nargs="*", help="module names without optional _test suffix")
    parser.add_argument("--suite", default="", choices=["", "all", "ui_state", "transition", "navigation_behavior", "business_behavior"])
    parser.add_argument("-v", "--verbose", action="count", default=2)
    args = parser.parse_args()
    if args.specs:
        raise SystemExit(run_named_specs(args.specs, args.verbose))
    raise SystemExit(discover_and_run(args.suite or "all", args.verbose))


if __name__ == "__main__":
    main()
