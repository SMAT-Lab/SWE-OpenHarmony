# -*- coding: utf-8 -*-
"""cleanup.py — Per-test reset / data restore for Quillpad (Hypium).

Isolation uses the public bundle manager's app-data clear followed by the
default launcher entry. The shell's documented fresh-install fixture then
provides the 10-note / 2-notebook / 3-tag baseline without a private route.
"""

try:
    from . import labels as L
    from .failure_classification import ShellContractBrokenError
except ImportError:
    import labels as L
    from failure_classification import ShellContractBrokenError


# Documented deterministic seed (mirrors ui_info/_seed/seed.sql) — used by
# tests to assert baseline counts before/after their own precondition setup.
SEED_MAIN_NOTES = list(L.MAIN_LIST_ORDER)        # 6 visible on main list
SEED_ARCHIVED = [L.NOTE_OLD_MEETING, L.NOTE_ARCHIVED_REFERENCE]
SEED_TRASHED = [L.NOTE_DRAFT, L.NOTE_DISCARDED_OUTLINE]
SEED_NOTEBOOKS = [L.NOTEBOOK_WORK, L.NOTEBOOK_PERSONAL]
SEED_TAGS = [L.TAG_IDEAS, L.TAG_TODO, L.TAG_URGENT]

SEED_MAIN_COUNT = len(SEED_MAIN_NOTES)


def reset_to_seed(driver):
    """Clear app data and land on the documented fresh-install main list.

    Every test calls this in setUp via helpers.fresh_start so it never depends
    on a prior test's mutations or on run order.
    """
    from pages import Pages
    p = Pages(driver)
    p.launch_fresh_install()
    try:
        p.assert_on_main_list()
    except Exception as exc:
        raise ShellContractBrokenError(
            f"surface=all_notes fixture=default_notes: {exc}"
        ) from exc
    return p


def clear_all(driver):
    """Hard reset: relaunch wiping all user data (empty DB).

    Used by empty-state scenarios (ML-26, NB-10, TG-11) that need a zeroed list.
    """
    from pages import Pages
    p = Pages(driver)
    p.launch_fresh_install(params={"benchmark_fixture": "empty_notes"})
    return p
