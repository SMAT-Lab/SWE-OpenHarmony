# -*- coding: utf-8 -*-
"""Scenario profile mapping for Notally Hypium setup."""

FIXTURES = {
    "default_notes": {"kind": "app_local_profile"},
    "empty_notes": {"kind": "empty_app_local_profile"},
    "platform_disabled": {"kind": "platform_or_external"},
}

SETUP_TO_FIXTURE = {
    "setup_notes": "default_notes",
    "setup_drawer": "default_notes",
    "setup_search": "default_notes",
    "setup_labels": "default_notes",
    "setup_settings": "default_notes",
    "setup_text_editor": "default_notes",
    "setup_list_editor": "default_notes",
    "setup_selection": "default_notes",
    "setup_deleted": "default_notes",
    "setup_archived": "default_notes",
}

def fixture_for_setup(setup_name):
    return SETUP_TO_FIXTURE.get(setup_name, "default_notes")

def assert_case_fixture(case):
    expected = fixture_for_setup(case.get("setup"))
    actual = case.get("profile_id", expected)
    if actual != expected:
        raise AssertionError("%s fixture mismatch: setup %s expects %s, got %s" % (case.get("spec_id"), case.get("setup"), expected, actual))
    if actual not in FIXTURES:
        raise AssertionError("%s unknown fixture %s" % (case.get("spec_id"), actual))
    return FIXTURES[actual]
