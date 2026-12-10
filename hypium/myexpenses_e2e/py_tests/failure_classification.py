# -*- coding: utf-8 -*-
"""Stable failure categories for the app's unittest runner."""

import unittest

SHELL_CONTRACT_BROKEN = "SHELL_CONTRACT_BROKEN"
LOCATOR_OR_SYNC_FAILURE = "LOCATOR_OR_SYNC_FAILURE"
INFRASTRUCTURE_FAILURE = "INFRASTRUCTURE_FAILURE"
ORACLE_NOT_RECONSTRUCTABLE = "ORACLE_NOT_RECONSTRUCTABLE"
IMPLEMENTATION_FAILURE = "IMPLEMENTATION_FAILURE"
_CATEGORIES = (
    SHELL_CONTRACT_BROKEN, LOCATOR_OR_SYNC_FAILURE, INFRASTRUCTURE_FAILURE,
    ORACLE_NOT_RECONSTRUCTABLE, IMPLEMENTATION_FAILURE,
)


class ClassifiedAssertionError(AssertionError):
    classification = IMPLEMENTATION_FAILURE

    def __init__(self, message=""):
        text = str(message)
        prefix = f"{self.classification}:"
        super().__init__(text if text.startswith(prefix) else f"{prefix} {text}".rstrip())


class ShellContractBrokenError(ClassifiedAssertionError):
    classification = SHELL_CONTRACT_BROKEN


class LocatorOrSyncError(ClassifiedAssertionError):
    classification = LOCATOR_OR_SYNC_FAILURE


class InfrastructureError(ClassifiedAssertionError):
    classification = INFRASTRUCTURE_FAILURE


class OracleNotReconstructableError(ClassifiedAssertionError):
    classification = ORACLE_NOT_RECONSTRUCTABLE


class ImplementationFailure(ClassifiedAssertionError):
    classification = IMPLEMENTATION_FAILURE


def classify_exception(exc):
    typed = getattr(exc, "classification", None)
    if typed in _CATEGORIES:
        return typed
    message = str(exc).lstrip()
    for category in _CATEGORIES:
        if message == category or message.startswith(f"{category}:"):
            return category
    return IMPLEMENTATION_FAILURE if isinstance(exc, AssertionError) else INFRASTRUCTURE_FAILURE


class ClassifiedTextTestResult(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.failure_classifications = []
        self.successful_tests = []

    def addSuccess(self, test):
        super().addSuccess(test)
        self.successful_tests.append(test)
        self.stream.writeln(f"test_result {test.id()} PASS 0ms")

    def _add(self, test, err):
        category = classify_exception(err[1])
        self.failure_classifications.append((test, category))
        if category == IMPLEMENTATION_FAILURE:
            super().addFailure(test, err)
        else:
            super().addError(test, err)

    def addFailure(self, test, err):
        self._add(test, err)

    def addError(self, test, err):
        self._add(test, err)

    def point_counts(self):
        passed = len(self.successful_tests)
        nonpassing = (
            len(self.failures) + len(self.errors) + len(self.skipped)
            + len(self.expectedFailures) + len(self.unexpectedSuccesses)
        )
        if passed + nonpassing != self.testsRun:
            raise RuntimeError(
                'unittest point accounting mismatch: '
                f'passed={passed} nonpassing={nonpassing} tests_run={self.testsRun}'
            )
        return passed, nonpassing

    def printErrors(self):
        super().printErrors()
        if self.failure_classifications:
            self.stream.writeln(self.separator1)
            self.stream.writeln("FAILURE CLASSIFICATION")
            for test, category in self.failure_classifications:
                self.stream.writeln(f"{category}: {self.getDescription(test)}")
