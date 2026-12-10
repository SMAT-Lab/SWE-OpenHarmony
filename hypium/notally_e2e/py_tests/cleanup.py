# -*- coding: utf-8 -*-
"""Per-test reset helpers for Notally Hypium."""

try:
    from .failure_classification import LocatorOrSyncError, ShellContractBrokenError
except ImportError:
    from failure_classification import LocatorOrSyncError, ShellContractBrokenError


def _ensure_text_note(pages, labels):
    pages.wait_for_selector(pages_text(labels.SAMPLE_TEXT_TITLE), timeout=4)
    pages.wait_for_selector(pages_text(labels.SAMPLE_TEXT_BODY), timeout=4)


def _ensure_checklist(pages, labels):
    pages.wait_for_selector(pages_text(labels.SAMPLE_LIST_TITLE), timeout=4)


def _ensure_work_label(pages, labels):
    pages.open_labels()
    pages.wait_for_selector(pages_text(labels.SAMPLE_LABEL), timeout=4)
    pages.open_notes()


def pages_text(value):
    from pages import text
    return text(value)


def pages_key(value):
    from pages import key
    return key(value)


def reset_to_seed(
    driver, ensure_text=True, ensure_checklist=True,
    ensure_label=False, assign_label=False,
):
    from pages import Pages
    import labels as L
    p = Pages(driver)
    p.launch_fresh_install()
    try:
        p.assert_on_notes()
    except LocatorOrSyncError:
        raise
    except Exception as exc:
        raise ShellContractBrokenError(
            f"surface=notes fixture=default_notes: {exc}"
        ) from exc
    if ensure_text or ensure_label:
        _ensure_text_note(p, L)
    if ensure_checklist:
        _ensure_checklist(p, L)
    if ensure_label:
        _ensure_work_label(p, L)
    if assign_label:
        _ensure_work_label(p, L)
    return p


def clear_all(driver):
    from pages import Pages
    p = Pages(driver)
    p.launch_clean(params={})
    return p
