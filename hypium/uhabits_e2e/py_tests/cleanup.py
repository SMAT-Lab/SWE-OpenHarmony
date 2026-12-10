# -*- coding: utf-8 -*-
"""Cleanup utilities for Loop Habit Tracker Hypium tests.

Resets the app to a clean baseline state between test cases.
"""
import time
from .helpers import reset_fresh_install, stop_app


def full_reset() -> None:
    """Clear app data through bundle manager and relaunch default entry."""
    reset_fresh_install()


def reset_prefs_only() -> None:
    """A public evaluator cannot edit private preference files selectively."""
    reset_fresh_install()


def reset_db_only() -> None:
    """A public evaluator cannot edit private database files selectively."""
    reset_fresh_install()
