#!/usr/bin/env python3
"""Focused standard-library tests for shared A2H failure classification."""

from __future__ import annotations

import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from hypium.common import failure_classification as subject
from hypium.common import result_protocol, unittest_runner


class FailureClassificationTests(unittest.TestCase):
    def test_plain_assertion_and_non_assertion_fallbacks(self):
        self.assertEqual(
            subject.classify_exception(AssertionError("ordinary mismatch")),
            subject.IMPLEMENTATION_FAILURE,
        )
        self.assertEqual(
            subject.classify_exception(RuntimeError("ability is not installed")),
            subject.INFRASTRUCTURE_FAILURE,
        )
        self.assertEqual(
            subject.classify_exception(ValueError("ordinary harness fault")),
            subject.INFRASTRUCTURE_FAILURE,
        )

    def test_typed_categories_preserve_classification_and_message(self):
        cases = (
            (subject.ShellContractBrokenError, subject.SHELL_CONTRACT_BROKEN),
            (subject.LocatorOrSyncError, subject.LOCATOR_OR_SYNC_FAILURE),
            (subject.InfrastructureError, subject.INFRASTRUCTURE_FAILURE),
            (subject.OracleNotReconstructableError, subject.ORACLE_NOT_RECONSTRUCTABLE),
            (subject.ImplementationFailure, subject.IMPLEMENTATION_FAILURE),
        )
        for error_type, category in cases:
            with self.subTest(category=category):
                error = error_type("detail")
                self.assertEqual(error.classification, category)
                self.assertEqual(str(error), f"{category}: detail")
                self.assertEqual(subject.classify_exception(error), category)

                already_prefixed = error_type(f"{category}: exact detail")
                self.assertEqual(str(already_prefixed), f"{category}: exact detail")

    def test_only_exact_category_prefixes_are_recognized(self):
        for category in subject._CATEGORIES:
            with self.subTest(category=category):
                self.assertEqual(subject.classify_exception(RuntimeError(category)), category)
                self.assertEqual(
                    subject.classify_exception(RuntimeError(f"{category}: detail")),
                    category,
                )
                self.assertEqual(
                    subject.classify_exception(RuntimeError(f" {category}: detail")),
                    subject.INFRASTRUCTURE_FAILURE,
                )
                self.assertEqual(
                    subject.classify_exception(RuntimeError(f"{category} detail")),
                    subject.INFRASTRUCTURE_FAILURE,
                )

    def test_typed_classification_takes_precedence_over_message(self):
        class TypedRuntimeError(RuntimeError):
            classification = subject.ORACLE_NOT_RECONSTRUCTABLE

        error = TypedRuntimeError("IMPLEMENTATION_FAILURE: misleading message")
        self.assertEqual(
            subject.classify_exception(error),
            subject.ORACLE_NOT_RECONSTRUCTABLE,
        )

    def test_structured_result_routes_failures_and_errors_and_writes_native_statuses(self):
        class Cases(unittest.TestCase):
            def test_plain_assertion(self):
                raise AssertionError("ordinary mismatch")

            def test_typed_assertion(self):
                raise subject.LocatorOrSyncError("control absent")

            def test_runtime_error(self):
                raise RuntimeError("ability is not installed")

        with tempfile.TemporaryDirectory() as temporary:
            sidecar_path = Path(temporary) / "result.json"
            suite = unittest.defaultTestLoader.loadTestsFromTestCase(Cases)
            writer = result_protocol.SidecarWriter([{
                "module": "classification",
                "targets": unittest_runner.select_suite_targets(suite, "classification"),
            }], sidecar_path=sidecar_path)
            result = unittest_runner.StructuredTextRunner(
                stream=io.StringIO(),
                verbosity=2,
                resultclass=unittest_runner.StructuredTextTestResult,
                sidecar_writer=writer,
                failure_classifier=subject.classify_exception,
            ).run(suite)
            writer.finalize(
                run_status=unittest_runner._result_status_from_result(result, result.testsRun)
            )

            self.assertEqual(len(result.failures), 1)
            self.assertEqual(len(result.errors), 2)
            self.assertEqual(
                [category for _, category in result.failure_classifications],
                [
                    subject.IMPLEMENTATION_FAILURE,
                    subject.INFRASTRUCTURE_FAILURE,
                    subject.LOCATOR_OR_SYNC_FAILURE,
                ],
            )
            payload = json.loads(sidecar_path.read_text(encoding="utf-8"))
            statuses = {point["test"]: point["status"] for point in payload["points"]}
            self.assertEqual(
                statuses,
                {
                    "test_plain_assertion": subject.IMPLEMENTATION_FAILURE,
                    "test_runtime_error": subject.INFRASTRUCTURE_FAILURE,
                    "test_typed_assertion": subject.LOCATOR_OR_SYNC_FAILURE,
                },
            )
            self.assertEqual(payload["run_status"], "FAIL")
            self.assertTrue(payload["complete"])

    def test_single_native_status_becomes_sidecar_run_status(self):
        class Cases(unittest.TestCase):
            def test_oracle_failure(self):
                raise subject.OracleNotReconstructableError("oracle unavailable")

        with tempfile.TemporaryDirectory() as temporary:
            sidecar_path = Path(temporary) / "result.json"
            suite = unittest.defaultTestLoader.loadTestsFromTestCase(Cases)
            writer = result_protocol.SidecarWriter([{
                "module": "classification",
                "targets": unittest_runner.select_suite_targets(suite, "classification"),
            }], sidecar_path=sidecar_path)
            exit_code = unittest_runner.run_suite(
                suite,
                verbosity=0,
                resultclass=unittest_runner.StructuredTextTestResult,
                failure_classifier=subject.classify_exception,
                sidecar_writer=writer,
            )
            payload = json.loads(sidecar_path.read_text(encoding="utf-8"))
            self.assertEqual(exit_code, 1)
            self.assertEqual(
                payload["points"][0]["status"],
                subject.ORACLE_NOT_RECONSTRUCTABLE,
            )
            self.assertEqual(
                payload["run_status"],
                subject.ORACLE_NOT_RECONSTRUCTABLE,
            )

    def test_all_e2e_runners_use_shared_protocol(self):
        runners = sorted(ROOT.glob("hypium/*_e2e/py_tests/run_specs.py"))
        self.assertEqual(len(runners), 7)
        for runner in runners:
            with self.subTest(runner=runner):
                text = runner.read_text(encoding="utf-8")
                self.assertTrue(
                    "result_protocol" in text or "unittest_runner" in text,
                    f"{runner} does not integrate hypium.common structured protocol",
                )
                self.assertNotIn("failure_classifier=None", text)


if __name__ == "__main__":
    unittest.main()
