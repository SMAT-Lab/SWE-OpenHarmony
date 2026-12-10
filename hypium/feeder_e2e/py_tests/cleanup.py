# -*- coding: utf-8 -*-
"""
cleanup.py -- Per-test state reset for Feeder RSS Reader Hypium tests.

CRITICAL MANDATE: Every test MUST start from a CLEAN PROCESS.
`aa force-stop` BEFORE relaunch kills the running ability so the next launch
goes through `onCreate` -> fresh AppStorage (no residual in-memory state from a
prior test). Just calling `aa start` without force-stop reuses the running
process (`onNewWant`) and carries STALE state -- residual-process pollution.

Strategy:
- `clean_restart(driver)` resets app data with the public `bm clean` command,
  then launches the documented `feed_list` surface with `sample_feeds`.
- Persistence checks use `force_stop()` followed by a launch without a fixture.

Per the agent contract, cleanup is invoked from spec modules' setUp, NOT woven
into navigation (pages.py).
"""
import time
from typing import Dict, Optional
from hypium import UiDriver, BY

from .helpers import hdc_shell, launch_app, wait_for_any, BUNDLE
from .labels import L

# Live Index toolbar title (the running shell). Polled after the reset
# launch so the next test's first assertion runs against a ready page.
_READY_SENTINEL_TITLES = [L['toolbar_title_all_feeds'], L['empty_nothing_to_read']]

SEEDABLE_DATA_STATES = {
    'feed_list_empty',
    'feed_list_populated_articles',
    'saved_articles_populated',
    'article_reader_seed_article',
    'search_add_feed_error_or_url',
    'edit_feed_existing_feed',
    'settings_default_preferences',
}

PLATFORM_DATA_STATES = {
    'settings_platform_external_states',
    'sync_platform_chain_state',
    'text_settings_font_state',
    'background_platform_jobs_state',
    'external_entry_platform_state',
    'widget_platform_state',
}


def force_stop() -> None:
    """Kill the running ability so the next launch goes through onCreate.

    This is the PRIMARY process-isolation mechanism. Without it the new
    `aa start` attaches to the already-running ability (onNewWant) and the
    in-memory AppStorage -- feed list state / drawer / filter / bookmarks --
    from the previous test survives, producing false passes.
    """
    hdc_shell(f'aa force-stop {BUNDLE}')
    # Give the kernel a moment to actually tear down the process before the
    # next launch tries to spawn it again (cold-start race otherwise).
    time.sleep(0.6)


def _clean_bundle_data() -> bool:
    output = hdc_shell(f'bm clean -n {BUNDLE} -d', timeout=20)
    lowered = output.lower().replace('no error', '')
    if any(token in lowered for token in ('error', 'failed', 'invalid')):
        raise AssertionError(
            f'INFRASTRUCTURE_FAILURE: could not reset {BUNDLE} data: {output}'
        )
    time.sleep(0.4)
    return True


def cold_launch_main(driver: UiDriver = None, timeout: float = 10.0) -> None:
    """Cold-launch the app at the feed list (pages/Index).

    Polls for the main-page toolbar sentinel so the next test's first
    assertion runs against a fully-rendered live Index (not a transitional
    backdrop). Cold starts can take 3-5s; polling covers both cold and warm.
    Seeds test data on first launch so article-dependent tests have data.
    """
    launch_app(surface='feed_list', fixture='sample_feeds')
    deadline = time.time() + timeout
    while time.time() < deadline:
        if driver is not None:
            for sentinel in _READY_SENTINEL_TITLES:
                try:
                    if driver.find_component(BY.text(sentinel)) is not None:
                        break
                except Exception:
                    pass
            else:
                time.sleep(0.4)
                continue
            break
        else:
            time.sleep(2.0)
            break
    # Small settle so @StorageLink-driven list rows flush after the toolbar.
    time.sleep(0.5)


def clean_restart(driver: UiDriver = None) -> None:
    """PRIMARY per-test reset: force-stop -> cold launch at pages/Index.

    Every test's setUp MUST call this (directly or via reset_to_main) so each
    test starts from a clean process with fresh AppStorage. This is the
    isolation guarantee mandated by the contract.
    """
    force_stop()
    _clean_bundle_data()
    cold_launch_main(driver)


def reset_to_main(driver: UiDriver = None) -> None:
    """Back-compat alias for clean_restart (force-stop + cold launch at Index)."""
    clean_restart(driver)


def force_restart() -> None:
    """Force-stop then cold-start the app -- clears the router stack."""
    force_stop()
    launch_app(surface='feed_list')
    time.sleep(2.5)


def clear_app_data() -> bool:
    """Reset app-owned data through the public bundle-manager command."""
    force_stop()
    return _clean_bundle_data()


def clear_all_data() -> bool:
    """Contract-level alias for wiping persisted app state.

    Phase 3 fixture coverage expects a stable reset API. This function wraps the
    existing sandbox wipe and force-stops first so no running process keeps stale
    AppStorage or repository handles.
    """
    return clear_app_data()


def snapshot_state(name: str = 'default') -> Dict[str, str]:
    """Return a public fixture marker for compatibility with old harnesses."""
    return {'name': name, 'surface': 'feed_list', 'fixture': 'sample_feeds'}


def restore_state(snapshot: Optional[Dict[str, str]] = None,
                  driver: UiDriver = None,
                  seed: bool = True) -> None:
    """Restore the documented neutral fixture without private storage access."""
    clear_app_data()
    if seed:
        cold_launch_main(driver)
    else:
        launch_app(surface='feed_list')
        time.sleep(2.0)


def _setup_seeded_state(driver: UiDriver = None, surface: str = 'feed_list') -> None:
    force_stop()
    _clean_bundle_data()
    launch_app(surface=surface, fixture='sample_feeds')
    time.sleep(2.5)
    if driver is not None:
        expected = {
            'feed_list': [L['toolbar_title_all_feeds'], L['empty_nothing_to_read']],
            'add_feed': ['Add feed', 'Feed URL'],
            'settings': ['Settings'],
        }.get(surface, [])
        if expected and not wait_for_any(driver, expected, timeout=4):
            raise AssertionError(
                f'SHELL_CONTRACT_BROKEN: surface={surface} expected_any={expected}'
            )


def setup_data_state_feed_list_empty(driver: UiDriver = None) -> None:
    clear_all_data()
    launch_app(surface='feed_list')
    time.sleep(2.5)


def setup_data_state_feed_list_populated_articles(driver: UiDriver = None) -> None:
    _setup_seeded_state(driver, 'feed_list')


def setup_data_state_saved_articles_populated(driver: UiDriver = None) -> None:
    _setup_seeded_state(driver, 'feed_list')


def setup_data_state_article_reader_seed_article(driver: UiDriver = None) -> None:
    _setup_seeded_state(driver, 'feed_list')


def setup_data_state_search_add_feed_error_or_url(driver: UiDriver = None) -> None:
    _setup_seeded_state(driver, 'add_feed')


def setup_data_state_edit_feed_existing_feed(driver: UiDriver = None) -> None:
    _setup_seeded_state(driver, 'feed_list')


def setup_data_state_settings_default_preferences(driver: UiDriver = None) -> None:
    _setup_seeded_state(driver, 'settings')


def setup_data_state(fixture_state: str, driver: UiDriver = None) -> str:
    """Dispatch fixture setup by the public manifest fixture state."""
    if fixture_state in PLATFORM_DATA_STATES:
        return 'PLATFORM_EXTERNAL'
    helpers = {
        'feed_list_empty': setup_data_state_feed_list_empty,
        'feed_list_populated_articles': setup_data_state_feed_list_populated_articles,
        'saved_articles_populated': setup_data_state_saved_articles_populated,
        'article_reader_seed_article': setup_data_state_article_reader_seed_article,
        'search_add_feed_error_or_url': setup_data_state_search_add_feed_error_or_url,
        'edit_feed_existing_feed': setup_data_state_edit_feed_existing_feed,
        'settings_default_preferences': setup_data_state_settings_default_preferences,
    }
    helper = helpers.get(fixture_state)
    if helper is None:
        return 'UNKNOWN'
    helper(driver)
    return 'SEEDED'


def cleanse_dirty_prefs() -> None:
    """Force-stop then clear the prefs store so a test does not inherit
    another test's persisted preference toggles.

    The Feeder shell persists prefs (theme/sort/sync/display toggles) across
    cold restarts. A test that changes such a pref would leak it to the next
    test unless the prefs store is cleared. Call this from setUp of any test
    that asserts a pref's DEFAULT state.
    """
    clear_app_data()
