# -*- coding: utf-8 -*-
"""Stable failure categories for portable Hypium spec runners."""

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
    """Classify typed, category-prefixed, and ordinary exceptions."""
    typed = getattr(exc, "classification", None)
    if typed in _CATEGORIES:
        return typed
    message = str(exc)
    for category in _CATEGORIES:
        if message == category or message.startswith(f"{category}:"):
            return category
    if isinstance(exc, AssertionError):
        return IMPLEMENTATION_FAILURE
    return INFRASTRUCTURE_FAILURE
