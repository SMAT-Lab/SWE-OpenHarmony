# -*- coding: utf-8 -*-
"""Shared Hypium SDK exception groups for typed test failure handling."""
try:
    from hypium.exception import (
        HypiumBackendObjectDropped,
        HypiumComponentNotFoundError,
        HypiumOperationFailError,
        UiComponentDisappearError,
        UiDriverAAMSError,
        UiDriverCreateError,
    )
except ImportError:  # pragma: no cover - keeps static tooling usable without SDK.
    class _MissingHypiumSdkError(Exception):
        pass

    HypiumBackendObjectDropped = _MissingHypiumSdkError
    HypiumComponentNotFoundError = _MissingHypiumSdkError
    HypiumOperationFailError = _MissingHypiumSdkError
    UiComponentDisappearError = _MissingHypiumSdkError
    UiDriverAAMSError = _MissingHypiumSdkError
    UiDriverCreateError = _MissingHypiumSdkError

LOCATOR_EXCEPTIONS = (
    HypiumBackendObjectDropped,
    HypiumComponentNotFoundError,
    HypiumOperationFailError,
    UiComponentDisappearError,
    OSError,
    RuntimeError,
    TimeoutError,
)

DRIVER_EXCEPTIONS = (
    UiDriverAAMSError,
    UiDriverCreateError,
    ConnectionError,
    OSError,
    RuntimeError,
    TimeoutError,
)
