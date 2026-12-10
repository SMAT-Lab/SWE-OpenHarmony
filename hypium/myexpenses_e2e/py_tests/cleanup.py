# -*- coding: utf-8 -*-
"""Per-test cleanup and process isolation."""
import time
from .helpers import BUNDLE, hdc_shell, launch_app


def clean_restart(driver=None, surface=None, fixture=None):
    hdc_shell(f'aa force-stop {BUNDLE}', timeout=10)
    time.sleep(0.8)
    launch_app(surface=surface, fixture=fixture)
    time.sleep(1.0)


def reset_local_state(driver=None):
    hdc_shell(f'aa force-stop {BUNDLE}', timeout=10)
    time.sleep(0.5)
    hdc_shell(f'bm clean -n {BUNDLE} -d', timeout=20)
    launch_app(surface='onboarding_preferences', fixture='onboarding_preferences')
    time.sleep(0.8)
