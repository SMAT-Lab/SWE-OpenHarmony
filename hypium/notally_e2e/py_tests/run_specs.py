#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Spec-level Hypium runner for Notally."""
import argparse
import hashlib
import importlib
import json
import os
import sys
import unittest

try:
    from .failure_classification import classify_exception
except ImportError:
    from failure_classification import classify_exception

DEFAULT_MODULES = [
    'notally_001_checklist_spec_test',
    'notally_002_editors_persistence_spec_test',
    'notally_003_label_deletion_spec_test',
    'notally_004_labels_spec_test',
    'notally_005_lists_selection_spec_test',
    'notally_006_note_row_editor_spec_test',
    'notally_007_editor_tools_spec_test',
    'notally_008_folder_lifecycle_spec_test',
    'notally_009_edit_existing_note_spec_test',
    'notally_010_note_folder_actions_spec_test',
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


def _app_hash():
    hap_path = os.environ.get("NOTALLY_HAP", "").strip()
    if not hap_path:
        return ""
    try:
        digest = hashlib.sha256()
        with open(hap_path, "rb") as hap_file:
            for chunk in iter(lambda: hap_file.read(1024 * 1024), b""):
                digest.update(chunk)
        return digest.hexdigest()
    except OSError:
        return ""


def _run_suite(suite, verbosity):
    unittest_runner = _common_runner()
    sidecar_writer = unittest_runner.sidecar_writer_for_suite(suite)
    returncode = unittest_runner.run_suite(
        suite,
        verbosity=verbosity,
        resultclass=unittest_runner.StructuredTextTestResult,
        failure_classifier=classify_exception,
        sidecar_writer=sidecar_writer,
    )
    sidecar_writer.payload["app_hash"] = _app_hash()
    sidecar_writer._write()
    return returncode


def _write_app_hash():
    sidecar_path = os.environ.get("PY_HYPIUM_SIDECAR", "").strip()
    if not sidecar_path:
        return
    try:
        with open(sidecar_path, "r", encoding="utf-8") as sidecar_file:
            payload = json.load(sidecar_file)
        payload["app_hash"] = _app_hash()
        temporary = sidecar_path + ".app-hash.tmp"
        with open(temporary, "w", encoding="utf-8", newline="\n") as sidecar_file:
            json.dump(payload, sidecar_file, ensure_ascii=False, indent=2)
            sidecar_file.write("\n")
        os.replace(temporary, sidecar_path)
    except (OSError, ValueError):
        return


def run_named_specs(spec_names, verbosity=2):
    unittest_runner = _common_runner()
    returncode = unittest_runner.run_named_specs(
        spec_names,
        verbosity=verbosity,
        prepare_paths=prepare_paths,
        import_module=_import_module,
        suite_class_markers=SUITE_CLASS_MARKERS,
        resultclass=unittest_runner.StructuredTextTestResult,
        failure_classifier=classify_exception,
    )
    _write_app_hash()
    return returncode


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
