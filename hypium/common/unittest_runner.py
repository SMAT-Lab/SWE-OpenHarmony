# -*- coding: utf-8 -*-
"""Shared portable unittest runner with incremental structured sidecar writes."""

from __future__ import annotations

import argparse
import importlib
import os
import sys
import time
import traceback
import unittest
from collections.abc import Iterable
from typing import Any

from . import result_protocol


class StructuredTextTestResult(unittest.TextTestResult):
    """Unittest result that records canonical point outcomes to the shared sidecar."""

    def __init__(self, *args, sidecar_writer=None, failure_classifier=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.sidecar_writer = sidecar_writer
        self.failure_classifier = failure_classifier
        self.failure_classifications: list[tuple[unittest.case.TestCase, str]] = []
        self._started_at: dict[str, float] = {}

    def startTest(self, test):
        self._started_at[test.id()] = time.time()
        super().startTest(test)

    def stopTest(self, test):
        self._started_at.pop(test.id(), None)
        super().stopTest(test)

    def _duration_ms(self, test) -> int:
        started = self._started_at.get(test.id())
        if started is None:
            return 0
        return int((time.time() - started) * 1000)

    def _record(self, test, status: str, *, error: str = "") -> None:
        method = canonical_identity(test)
        duration_ms = self._duration_ms(test)
        if self.sidecar_writer is not None:
            self.sidecar_writer.record_result(
                method,
                status,
                duration_ms=duration_ms,
                error=error,
            )
        self.stream.writeln(f"test_result {method} {status} {duration_ms}ms")

    def addSuccess(self, test):
        super().addSuccess(test)
        self._record(test, result_protocol.PASS)

    def addSkip(self, test, reason):
        super().addSkip(test, reason)
        self._record(test, "SKIPPED", error=str(reason))

    def addExpectedFailure(self, test, err):
        super().addExpectedFailure(test, err)
        self._record(test, "EXPECTED_FAILURE", error=self._exc_text(err))

    def addUnexpectedSuccess(self, test):
        super().addUnexpectedSuccess(test)
        self._record(test, "UNEXPECTED_SUCCESS")

    def addFailure(self, test, err):
        self._record_non_success(test, err)

    def addError(self, test, err):
        self._record_non_success(test, err)

    def _exc_text(self, err) -> str:
        return "".join(traceback.format_exception(*err)).rstrip()

    def _record_non_success(self, test, err) -> None:
        classification = "ERROR"
        if self.failure_classifier is not None:
            classification = str(self.failure_classifier(err[1]) or "ERROR")
        self.failure_classifications.append((test, classification))
        if classification == "IMPLEMENTATION_FAILURE":
            super().addFailure(test, err)
        else:
            super().addError(test, err)
        self._record(test, classification, error=self._exc_text(err))

    def printErrors(self):
        super().printErrors()
        if not self.failure_classifications:
            return
        self.stream.writeln(self.separator1)
        self.stream.writeln("FAILURE CLASSIFICATION")
        for test, classification in self.failure_classifications:
            self.stream.writeln(f"{classification}: {self.getDescription(test)}")

    def point_counts(self) -> tuple[int, int]:
        passed = self.testsRun - (
            len(self.failures)
            + len(self.errors)
            + len(self.skipped)
            + len(self.expectedFailures)
            + len(self.unexpectedSuccesses)
        )
        nonpassing = self.testsRun - passed
        return passed, nonpassing


class StructuredTextRunner(unittest.TextTestRunner):
    def __init__(self, *args, sidecar_writer=None, failure_classifier=None, **kwargs):
        kwargs.setdefault("failfast", False)
        self.sidecar_writer = sidecar_writer
        self.failure_classifier = failure_classifier
        super().__init__(*args, **kwargs)

    def _makeResult(self):
        return self.resultclass(
            self.stream,
            self.descriptions,
            self.verbosity,
            sidecar_writer=self.sidecar_writer,
            failure_classifier=self.failure_classifier,
        )


def prepare_paths_default():
    return None


def iter_tests(suite: unittest.TestSuite):
    for item in suite:
        if isinstance(item, unittest.TestSuite):
            yield from iter_tests(item)
        else:
            yield item


def import_module_default(module_name: str):
    if __package__:
        return importlib.import_module("." + module_name, __package__)
    return importlib.import_module("py_tests." + module_name)


def load_module_suite(loader, module_name: str, import_module):
    try:
        suite = loader.loadTestsFromModule(import_module(module_name))
        if suite.countTestCases() == 0:
            raise RuntimeError("wrapper selected zero tests")
        return suite
    except Exception as exc:
        print(
            "INFRASTRUCTURE_FAILURE: "
            f"could not load {module_name}: {type(exc).__name__}: {exc}",
            file=sys.stderr,
            flush=True,
        )
        return None


def canonical_identity(test) -> str:
    module_name = getattr(test.__class__, "__module__", "")
    class_name = getattr(test.__class__, "__name__", "")
    method_name = getattr(test, "_testMethodName", "")
    return result_protocol.canonical_method(module_name.split(".")[-1], class_name, method_name)



def select_suite_targets(suite: unittest.TestSuite, suite_name: str) -> list[dict[str, Any]]:
    targets: list[dict[str, Any]] = []
    for index, test in enumerate(iter_tests(suite)):
        targets.append({
            "module": getattr(test.__class__, "__module__", "").split(".")[-1],
            "class": test.__class__.__name__,
            "test": test._testMethodName,
            "suite": suite_name,
            "index": index,
        })
    return targets


def sidecar_writer_for_suite(suite: unittest.TestSuite, suite_name: str = "suite"):
    return result_protocol.SidecarWriter([
        {"module": suite_name, "targets": select_suite_targets(suite, suite_name)}
    ])


def _result_status_from_result(result: StructuredTextTestResult, tests_run: int) -> str:
    if tests_run == 0:
        return "INFRASTRUCTURE_FAILURE"
    if result.wasSuccessful():
        return result_protocol.PASS
    classifications = [classification for _, classification in result.failure_classifications]
    if classifications and len(set(classifications)) == 1:
        return classifications[0]
    if result.failures and not result.errors:
        return "FAIL"
    if result.errors and not result.failures:
        return "ERROR"
    return "FAIL"


def _report_pre_run_failure(exc, sidecar_writer=None):
    message = f"INFRASTRUCTURE_FAILURE: test runner failed: {type(exc).__name__}: {exc}"
    print(message, file=sys.stderr)
    if sidecar_writer is not None:
        sidecar_writer.fail_before_run(message)
    return 1


def run_suite(
    suite: unittest.TestSuite,
    *,
    verbosity: int,
    resultclass,
    failure_classifier,
    sidecar_writer,
    report_point_accounting: bool = False,
):
    if suite.countTestCases() == 0:
        return _report_pre_run_failure(RuntimeError("test suite selected zero tests"), sidecar_writer)
    try:
        result = StructuredTextRunner(
            verbosity=verbosity,
            resultclass=resultclass,
            sidecar_writer=sidecar_writer,
            failure_classifier=failure_classifier,
        ).run(suite)
    except Exception as exc:
        return _report_pre_run_failure(exc, sidecar_writer)
    tests_run = int(result.testsRun)
    passed, nonpassing = result.point_counts()
    if report_point_accounting:
        print(
            f"POINT ACCOUNTING: passed={passed} nonpassing={nonpassing} tests_run={tests_run}",
            flush=True,
        )
    sidecar_writer.finalize(run_status=_result_status_from_result(result, tests_run))
    return 0 if result.wasSuccessful() else 1


def build_selected_suites(module_names: list[str], import_module, suite_filter: str, suite_class_markers: dict[str, str]):
    loader = unittest.TestLoader()
    selected: list[dict[str, Any]] = []
    for module_name in module_names:
        suite = load_module_suite(loader, module_name, import_module)
        if suite is None:
            return None
        if suite_filter != "all":
            marker = suite_class_markers[suite_filter]
            filtered = unittest.TestSuite()
            for test in iter_tests(suite):
                if marker in test.__class__.__name__:
                    filtered.addTest(test)
            suite = filtered
        selected.append({"module": module_name, "suite": suite})
    return selected


def execute_modules(
    module_names: list[str],
    *,
    verbosity: int,
    suite_filter: str,
    suite_class_markers: dict[str, str],
    prepare_paths=prepare_paths_default,
    import_module=import_module_default,
    resultclass=StructuredTextTestResult,
    failure_classifier=None,
    report_point_accounting: bool = False,
):
    prepare_paths()
    selected = build_selected_suites(module_names, import_module, suite_filter, suite_class_markers)
    suite_targets = []
    if selected is not None:
        for entry in selected:
            suite = entry["suite"]
            targets = select_suite_targets(suite, entry["module"])
            suite_targets.append({"module": entry["module"], "targets": targets})
    sidecar_writer = result_protocol.SidecarWriter(suite_targets)
    if selected is None:
        sidecar_writer.fail_before_run("INFRASTRUCTURE_FAILURE: could not load requested test modules")
        return 1
    aggregate = unittest.TestSuite()
    for entry in selected:
        suite = entry["suite"]
        if suite.countTestCases() == 0:
            return _report_pre_run_failure(RuntimeError("test suite selected zero tests"), sidecar_writer)
        aggregate.addTests(suite)
    return run_suite(
        aggregate,
        verbosity=verbosity,
        resultclass=resultclass,
        failure_classifier=failure_classifier,
        sidecar_writer=sidecar_writer,
        report_point_accounting=report_point_accounting,
    )


def run_named_specs(
    spec_names: Iterable[str],
    *,
    verbosity: int,
    prepare_paths=prepare_paths_default,
    import_module=import_module_default,
    suite_class_markers: dict[str, str],
    resultclass=StructuredTextTestResult,
    failure_classifier=None,
    report_point_accounting: bool = False,
):
    module_names = [name if name.endswith("_test") else name + "_test" for name in spec_names]
    expected_spec = os.environ.get("A2H_HYPIUM_SPEC")
    if expected_spec:
        expected_module = expected_spec if expected_spec.endswith("_test") else expected_spec + "_test"
        if module_names != [expected_module]:
            raise ValueError(
                "selected modules must exactly match A2H_HYPIUM_SPEC: "
                f"{module_names!r} != {[expected_module]!r}"
            )
    return execute_modules(
        module_names,
        verbosity=verbosity,
        suite_filter="all",
        suite_class_markers=suite_class_markers,
        prepare_paths=prepare_paths,
        import_module=import_module,
        resultclass=resultclass,
        failure_classifier=failure_classifier,
        report_point_accounting=report_point_accounting,
    )


def discover_and_run(
    default_modules: list[str],
    *,
    suite_filter: str,
    verbosity: int,
    prepare_paths=prepare_paths_default,
    import_module=import_module_default,
    suite_class_markers: dict[str, str],
    resultclass=StructuredTextTestResult,
    failure_classifier=None,
    report_point_accounting: bool = False,
):
    return execute_modules(
        list(default_modules),
        verbosity=verbosity,
        suite_filter=suite_filter,
        suite_class_markers=suite_class_markers,
        prepare_paths=prepare_paths,
        import_module=import_module,
        resultclass=resultclass,
        failure_classifier=failure_classifier,
        report_point_accounting=report_point_accounting,
    )


def build_argument_parser(description: str, suite_choices: list[str]):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("specs", nargs="*", help="module names without optional _test suffix")
    parser.add_argument("--suite", default="", choices=suite_choices)
    parser.add_argument("-v", "--verbose", action="count", default=2)
    return parser
