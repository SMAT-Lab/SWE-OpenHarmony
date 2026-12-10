# -*- coding: utf-8 -*-
"""Shared failure taxonomy for portable Hypium spec runners."""

import unittest


SHELL_CONTRACT_BROKEN = "SHELL_CONTRACT_BROKEN"
LOCATOR_OR_SYNC_FAILURE = "LOCATOR_OR_SYNC_FAILURE"
INFRASTRUCTURE_FAILURE = "INFRASTRUCTURE_FAILURE"
ORACLE_NOT_RECONSTRUCTABLE = "ORACLE_NOT_RECONSTRUCTABLE"
IMPLEMENTATION_FAILURE = "IMPLEMENTATION_FAILURE"

_CATEGORIES = (
    SHELL_CONTRACT_BROKEN,
    LOCATOR_OR_SYNC_FAILURE,
    INFRASTRUCTURE_FAILURE,
    ORACLE_NOT_RECONSTRUCTABLE,
    IMPLEMENTATION_FAILURE,
)


class ClassifiedAssertionError(AssertionError):
    """Assertion carrying a stable machine-readable failure category."""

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
    """Classify typed errors and legacy category-prefixed exceptions."""
    typed = getattr(exc, "classification", None)
    if typed in _CATEGORIES:
        return typed
    message = str(exc).lstrip()
    for category in _CATEGORIES:
        if message == category or message.startswith(f"{category}:"):
            return category
    if isinstance(exc, AssertionError):
        return IMPLEMENTATION_FAILURE
    return INFRASTRUCTURE_FAILURE


class ClassifiedTextTestResult(unittest.TextTestResult):
    """Keep implementation mismatches as failures and route harness faults to errors."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.failure_classifications = []

    def getDescription(self, test):
        """Keep optional unittest docstrings on one parseable result line."""
        description = str(test)
        short_description = test.shortDescription()
        if self.descriptions and short_description:
            normalized = " ".join(short_description.split())
            return f"{description} -- {normalized}"
        return description

    def _record(self, test, err):
        classification = classify_exception(err[1])
        self.failure_classifications.append((test, classification))
        return classification

    def addFailure(self, test, err):
        classification = self._record(test, err)
        if classification == IMPLEMENTATION_FAILURE:
            super().addFailure(test, err)
        else:
            super().addError(test, err)

    def addError(self, test, err):
        classification = self._record(test, err)
        if classification == IMPLEMENTATION_FAILURE:
            super().addFailure(test, err)
        else:
            super().addError(test, err)

    def printErrors(self):
        super().printErrors()
        if not self.failure_classifications:
            return
        self.stream.writeln(self.separator1)
        self.stream.writeln("FAILURE CLASSIFICATION")
        for test, classification in self.failure_classifications:
            self.stream.writeln(f"{classification}: {self.getDescription(test)}")
