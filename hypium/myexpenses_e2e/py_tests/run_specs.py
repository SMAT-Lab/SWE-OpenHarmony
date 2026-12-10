#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Runner for My Expenses Hypium tests."""
import argparse
import importlib
import os
import sys
import unittest

try:
    from .failure_classification import classify_exception
except ImportError:
    from failure_classification import classify_exception


SUITE_CLASS_MARKERS = {
    'ui_state': 'UiState',
    'transition': 'Transition',
    'navigation_behavior': 'NavigationBehavior',
    'business_behavior': 'BusinessBehavior',
    'manual_regression': 'ManualInteractionRegression',
}

ACTIVE_MODULES = [
    'myexpenses_001_onboarding_first_account_test',
    'myexpenses_002_accounts_home_navigation_test',
    'myexpenses_003_transactions_crud_filter_test',
    'myexpenses_004_transfers_tags_sort_test',
    'myexpenses_005_bottom_navigation_test',
    'myexpenses_006_account_actions_test',
    'myexpenses_007_settings_category_outcomes_test',
    'myexpenses_008_privacy_auto_backup_test',
    'myexpenses_009_settings_preferences_test',
    'myexpenses_010_shortcut_controls_test',
]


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
        return importlib.import_module('.' + module_name, __package__)
    return importlib.import_module('py_tests.' + module_name)


def _run_suite(suite, verbosity):
    unittest_runner = _common_runner()
    sidecar_writer = unittest_runner.sidecar_writer_for_suite(suite)
    return unittest_runner.run_suite(
        suite,
        verbosity=verbosity,
        resultclass=unittest_runner.StructuredTextTestResult,
        failure_classifier=classify_exception,
        sidecar_writer=sidecar_writer,
        report_point_accounting=True,
    )


def discover_and_run(suite_filter='all', verbosity=2):
    unittest_runner = _common_runner()
    return unittest_runner.discover_and_run(
        ACTIVE_MODULES,
        suite_filter=suite_filter,
        verbosity=verbosity,
        prepare_paths=prepare_paths,
        import_module=_import_module,
        suite_class_markers=SUITE_CLASS_MARKERS,
        resultclass=unittest_runner.StructuredTextTestResult,
        failure_classifier=classify_exception,
        report_point_accounting=True,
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
        report_point_accounting=True,
    )


def main():
    parser = argparse.ArgumentParser(description='My Expenses Hypium public test runner')
    parser.add_argument('specs', nargs='*', help='specific *_test modules without the _test suffix')
    parser.add_argument('--suite', default='', choices=['', 'all', 'ui_state', 'transition', 'navigation_behavior', 'business_behavior', 'manual_regression'])
    parser.add_argument('-v', '--verbose', action='count', default=2)
    args = parser.parse_args()
    if args.specs:
        raise SystemExit(run_named_specs(args.specs, args.verbose))
    raise SystemExit(discover_and_run(args.suite or 'all', args.verbose))


if __name__ == '__main__':
    main()
