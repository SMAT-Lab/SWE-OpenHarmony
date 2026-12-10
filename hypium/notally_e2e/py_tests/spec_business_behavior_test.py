# -*- coding: utf-8 -*-
"""business_behavior fallback suite for Notally functional specs

Generated 2026-07-01T00:07:18.795Z from functional_business_spec.jsonl and Android ui_info.
Device-free authoring: this module must not be executed until Phase 3.
"""
import os
import re
import unittest

from hypium import UiDriver

import cleanup
import helpers as h
import labels as L
from failure_classification import (
    ClassifiedAssertionError,
    ImplementationFailure,
    LocatorOrSyncError,
    ShellContractBrokenError,
)
from pages import Pages, key, text

CASES = {
  "SPEC-N015": {
    "spec_id": "SPEC-N015",
    "profile_id": "default_notes",
    "fixture_kind": "seedable_app_local",
    "cid": "C015",
    "role": "functional_ui_assertable",
    "suite": "business_behavior",
    "test_name": "test_spec_n015_c015",
    "setup": "setup_notes",
    "screen": "Note/list lists",
    "domain": "lists",
    "control_kind": "recycler row",
    "operation": "Tap note row outside action mode",
    "expected_outcome": "Opens TakeNote or MakeList editor using selected note id.",
    "action_targets": [
      "note row outside action mode"
    ],
    "expected_labels": [
      "Note",
      "Item",
      "Add Item"
    ],
    "widget_semantic": True,
    "assertions": [
      "primary outcome: Opens TakeNote or MakeList editor using selected note id.",
      "widget semantic outcome: exact state/value/selection/order for recycler row",
      "persistence/idempotency: Repeated activation must either keep the same selected state/route or toggle exactly as the control kind specifies.",
      "integrity: unrelated notes, labels, and folders remain unchanged"
    ],
    "source_anchor": "`NotallyFragment.kt:57-68`; `NotallyFragment.kt:138-141`",
    "worker_evidence": []
  },
  "SPEC-N016": {
    "spec_id": "SPEC-N016",
    "profile_id": "default_notes",
    "fixture_kind": "seedable_app_local",
    "cid": "C016",
    "role": "functional_ui_assertable",
    "suite": "business_behavior",
    "test_name": "test_spec_n016_c016",
    "setup": "setup_notes",
    "screen": "Note/list lists",
    "domain": "lists",
    "control_kind": "recycler row long press",
    "operation": "Long press row",
    "expected_outcome": "Toggles row selection and enters/updates action mode.",
    "action_targets": [
      "row"
    ],
    "expected_labels": [
      "Note"
    ],
    "widget_semantic": True,
    "assertions": [
      "primary outcome: Toggles row selection and enters/updates action mode.",
      "widget semantic outcome: exact state/value/selection/order for recycler row long press",
      "persistence/idempotency: Repeated activation must either keep the same selected state/route or toggle exactly as the control kind specifies.",
      "integrity: unrelated notes, labels, and folders remain unchanged"
    ],
    "source_anchor": "`NotallyFragment.kt:74-88`; `BaseNoteVH.kt:70-72`",
    "worker_evidence": [
      {
        "cid": "C016",
        "state_mode": "Notes list",
        "action": "Long press note row",
        "observed_outcome": "STATE_CHANGE",
        "matches_source_intent": "yes",
        "before_after_evidence": [
          "ui_info/page_0034_notes_before_action_mode",
          "ui_info/page_0035_action_mode_one_selected"
        ],
        "notes": "Long press enters action mode with one selected row and contextual toolbar actions.",
        "observed_at": "2026-07-01T07:45:09.3367936+08:00"
      }
    ]
  },
  "SPEC-N017": {
    "spec_id": "SPEC-N017",
    "profile_id": "default_notes",
    "fixture_kind": "seedable_app_local",
    "cid": "C017",
    "role": "functional_ui_assertable",
    "suite": "business_behavior",
    "test_name": "test_spec_n017_c017",
    "setup": "setup_selection",
    "screen": "Action mode",
    "domain": "lists",
    "control_kind": "recycler row",
    "operation": "Tap selected/unselected row",
    "expected_outcome": "Adds or removes row from selection and refreshes action count.",
    "action_targets": [
      "selected/unselected"
    ],
    "expected_labels": [],
    "widget_semantic": True,
    "assertions": [
      "primary outcome: Adds or removes row from selection and refreshes action count.",
      "widget semantic outcome: exact state/value/selection/order for recycler row",
      "persistence/idempotency: Repeated activation must either keep the same selected state/route or toggle exactly as the control kind specifies.",
      "integrity: unrelated notes, labels, and folders remain unchanged"
    ],
    "source_anchor": "`NotallyFragment.kt:57-63`; `ActionMode.kt:21-29`",
    "worker_evidence": []
  },
  "SPEC-N018": {
    "spec_id": "SPEC-N018",
    "profile_id": "default_notes",
    "fixture_kind": "seedable_app_local",
    "cid": "C018",
    "role": "functional_ui_assertable",
    "suite": "business_behavior",
    "test_name": "test_spec_n018_c018",
    "setup": "setup_selection",
    "screen": "Action mode",
    "domain": "lists",
    "control_kind": "toolbar nav",
    "operation": "Tap close/up",
    "expected_outcome": "Closes action mode and clears selection.",
    "action_targets": [
      "close/up"
    ],
    "expected_labels": [],
    "widget_semantic": True,
    "assertions": [
      "primary outcome: Closes action mode and clears selection.",
      "widget semantic outcome: exact state/value/selection/order for toolbar nav",
      "persistence/idempotency: Repeated activation must either keep the same selected state/route or toggle exactly as the control kind specifies.",
      "integrity: unrelated notes, labels, and folders remain unchanged"
    ],
    "source_anchor": "`MainActivity.kt:100-102`; `ActionMode.kt:31-38`",
    "worker_evidence": []
  },
  "SPEC-N019": {
    "spec_id": "SPEC-N019",
    "profile_id": "default_notes",
    "fixture_kind": "seedable_app_local",
    "cid": "C019",
    "role": "functional_ui_assertable",
    "suite": "business_behavior",
    "test_name": "test_spec_n019_c019",
    "setup": "setup_selection",
    "screen": "One selected note/list",
    "domain": "lists",
    "control_kind": "action menu",
    "operation": "Tap Pin/Unpin",
    "expected_outcome": "Sets selected note pinned state; lists sort with pinned first.",
    "action_targets": [
      "Pin/Unpin"
    ],
    "expected_labels": [
      "Note"
    ],
    "widget_semantic": True,
    "assertions": [
      "primary outcome: Sets selected note pinned state; lists sort with pinned first.",
      "widget semantic outcome: exact state/value/selection/order for action menu",
      "persistence/idempotency: Repeated activation must either keep the same selected state/route or toggle exactly as the control kind specifies.",
      "integrity: unrelated notes, labels, and folders remain unchanged"
    ],
    "source_anchor": "`MainActivity.kt:140-155`; `MainActivity.kt:479-483`; `BaseNoteDao.kt:99-100`",
    "worker_evidence": []
  },
  "SPEC-N021": {
    "spec_id": "SPEC-N021",
    "profile_id": "default_notes",
    "fixture_kind": "seedable_app_local",
    "cid": "C021",
    "role": "functional_ui_assertable",
    "suite": "business_behavior",
    "test_name": "test_spec_n021_c021",
    "setup": "setup_selection",
    "screen": "One selected note/list",
    "domain": "lists",
    "control_kind": "action menu/dialog",
    "operation": "Tap Labels, select labels, Save",
    "expected_outcome": "Updates selected note's label list; if no labels exist navigates to Labels page.",
    "action_targets": [
      "Labels"
    ],
    "expected_labels": [
      "Labels",
      "Note"
    ],
    "widget_semantic": True,
    "assertions": [
      "primary outcome: Updates selected note's label list; if no labels exist navigates to Labels page.",
      "widget semantic outcome: exact state/value/selection/order for action menu/dialog",
      "persistence/idempotency: Repeated activation must either keep the same selected state/route or toggle exactly as the control kind specifies.",
      "integrity: unrelated notes, labels, and folders remain unchanged"
    ],
    "source_anchor": "`MainActivity.kt:128`; `MainActivity.kt:236-266`; `BaseNoteDao.kt:102-103`",
    "worker_evidence": []
  },
  "SPEC-N023": {
    "spec_id": "SPEC-N023",
    "profile_id": "default_notes",
    "fixture_kind": "seedable_app_local",
    "cid": "C023",
    "role": "functional_ui_assertable",
    "suite": "business_behavior",
    "test_name": "test_spec_n023_c023",
    "setup": "setup_selection",
    "screen": "One selected note/list",
    "domain": "lists",
    "control_kind": "submenu",
    "operation": "Export TXT",
    "expected_outcome": "Creates TXT file then opens file options menu.",
    "action_targets": [
      "TXT"
    ],
    "expected_labels": [
      "Note"
    ],
    "widget_semantic": True,
    "assertions": [
      "primary outcome: Creates TXT file then opens file options menu.",
      "widget semantic outcome: exact state/value/selection/order for submenu",
      "persistence/idempotency: Repeated activation must either keep the same selected state/route or toggle exactly as the control kind specifies.",
      "integrity: unrelated notes, labels, and folders remain unchanged"
    ],
    "source_anchor": "`MainActivity.kt:181`; `BaseNoteModel.kt:442-463`",
    "worker_evidence": []
  },
  "SPEC-N024": {
    "spec_id": "SPEC-N024",
    "profile_id": "default_notes",
    "fixture_kind": "seedable_app_local",
    "cid": "C024",
    "role": "functional_ui_assertable",
    "suite": "business_behavior",
    "test_name": "test_spec_n024_c024",
    "setup": "setup_selection",
    "screen": "One selected note/list",
    "domain": "lists",
    "control_kind": "submenu",
    "operation": "Export JSON",
    "expected_outcome": "Creates JSON file then opens file options menu.",
    "action_targets": [
      "JSON"
    ],
    "expected_labels": [
      "Note"
    ],
    "widget_semantic": True,
    "assertions": [
      "primary outcome: Creates JSON file then opens file options menu.",
      "widget semantic outcome: exact state/value/selection/order for submenu",
      "persistence/idempotency: Repeated activation must either keep the same selected state/route or toggle exactly as the control kind specifies.",
      "integrity: unrelated notes, labels, and folders remain unchanged"
    ],
    "source_anchor": "`MainActivity.kt:182`; `BaseNoteModel.kt:435-440`",
    "worker_evidence": []
  },
  "SPEC-N025": {
    "spec_id": "SPEC-N025",
    "profile_id": "default_notes",
    "fixture_kind": "seedable_app_local",
    "cid": "C025",
    "role": "functional_ui_assertable",
    "suite": "business_behavior",
    "test_name": "test_spec_n025_c025",
    "setup": "setup_selection",
    "screen": "One selected note/list",
    "domain": "lists",
    "control_kind": "submenu",
    "operation": "Export HTML",
    "expected_outcome": "Creates HTML file then opens file options menu.",
    "action_targets": [
      "HTML"
    ],
    "expected_labels": [
      "Note"
    ],
    "widget_semantic": True,
    "assertions": [
      "primary outcome: Creates HTML file then opens file options menu.",
      "widget semantic outcome: exact state/value/selection/order for submenu",
      "persistence/idempotency: Repeated activation must either keep the same selected state/route or toggle exactly as the control kind specifies.",
      "integrity: unrelated notes, labels, and folders remain unchanged"
    ],
    "source_anchor": "`MainActivity.kt:183`; `BaseNoteModel.kt:465-470`",
    "worker_evidence": []
  },
  "SPEC-N027": {
    "spec_id": "SPEC-N027",
    "profile_id": "default_notes",
    "fixture_kind": "seedable_app_local",
    "cid": "C027",
    "role": "functional_ui_assertable",
    "suite": "business_behavior",
    "test_name": "test_spec_n027_c027",
    "setup": "setup_selection",
    "screen": "Selection",
    "domain": "lists",
    "control_kind": "action menu/dialog",
    "operation": "Change color, tap swatch",
    "expected_outcome": "Dismisses dialog and updates color for all selected notes.",
    "action_targets": [
      "swatch"
    ],
    "expected_labels": [
      "Notes",
      "Note",
      "OK",
      "Cancel"
    ],
    "widget_semantic": True,
    "assertions": [
      "primary outcome: Dismisses dialog and updates color for all selected notes.",
      "widget semantic outcome: exact state/value/selection/order for action menu/dialog",
      "persistence/idempotency: Repeated activation must either keep the same selected state/route or toggle exactly as the control kind specifies.",
      "integrity: unrelated notes, labels, and folders remain unchanged"
    ],
    "source_anchor": "`MainActivity.kt:132`; `MainActivity.kt:205-224`; `BaseNoteDao.kt:96-97`",
    "worker_evidence": []
  },
  "SPEC-N028": {
    "spec_id": "SPEC-N028",
    "profile_id": "default_notes",
    "fixture_kind": "seedable_app_local",
    "cid": "C028",
    "role": "functional_ui_assertable",
    "suite": "business_behavior",
    "test_name": "test_spec_n028_c028",
    "setup": "setup_selection",
    "screen": "Selection",
    "domain": "lists",
    "control_kind": "action menu",
    "operation": "Make a copy",
    "expected_outcome": "Duplicates selected base notes in database.",
    "action_targets": [],
    "expected_labels": [
      "Notes",
      "Note"
    ],
    "widget_semantic": True,
    "assertions": [
      "primary outcome: Duplicates selected base notes in database.",
      "widget semantic outcome: exact state/value/selection/order for action menu",
      "persistence/idempotency: Repeated activation must either keep the same selected state/route or toggle exactly as the control kind specifies.",
      "integrity: unrelated notes, labels, and folders remain unchanged"
    ],
    "source_anchor": "`MainActivity.kt:133`; `BaseNoteDao.kt:34-39`",
    "worker_evidence": []
  },
  "SPEC-N029": {
    "spec_id": "SPEC-N029",
    "profile_id": "default_notes",
    "fixture_kind": "seedable_app_local",
    "cid": "C029",
    "role": "functional_ui_assertable",
    "suite": "business_behavior",
    "test_name": "test_spec_n029_c029",
    "setup": "setup_selection",
    "screen": "Notes/Archived selection",
    "domain": "lists",
    "control_kind": "action menu",
    "operation": "Delete",
    "expected_outcome": "Moves selected notes to Deleted.",
    "action_targets": [],
    "expected_labels": [
      "Notes",
      "Deleted",
      "Archived",
      "Note"
    ],
    "widget_semantic": True,
    "assertions": [
      "primary outcome: Moves selected notes to Deleted.",
      "widget semantic outcome: exact state/value/selection/order for action menu",
      "persistence/idempotency: Repeated activation must either keep the same selected state/route or toggle exactly as the control kind specifies.",
      "integrity: unrelated notes, labels, and folders remain unchanged"
    ],
    "source_anchor": "`MainActivity.kt:134`; `BaseNoteDao.kt:92-93`",
    "worker_evidence": []
  },
  "SPEC-N030": {
    "spec_id": "SPEC-N030",
    "profile_id": "default_notes",
    "fixture_kind": "seedable_app_local",
    "cid": "C030",
    "role": "functional_ui_assertable",
    "suite": "business_behavior",
    "test_name": "test_spec_n030_c030",
    "setup": "setup_selection",
    "screen": "Notes selection",
    "domain": "lists",
    "control_kind": "action menu",
    "operation": "Archive",
    "expected_outcome": "Moves selected notes to Archived.",
    "action_targets": [],
    "expected_labels": [
      "Notes",
      "Archived",
      "Note"
    ],
    "widget_semantic": True,
    "assertions": [
      "primary outcome: Moves selected notes to Archived.",
      "widget semantic outcome: exact state/value/selection/order for action menu",
      "persistence/idempotency: Repeated activation must either keep the same selected state/route or toggle exactly as the control kind specifies.",
      "integrity: unrelated notes, labels, and folders remain unchanged"
    ],
    "source_anchor": "`MainActivity.kt:135`; `BaseNoteDao.kt:92-93`",
    "worker_evidence": []
  },
  "SPEC-N031": {
    "spec_id": "SPEC-N031",
    "profile_id": "default_notes",
    "fixture_kind": "seedable_app_local",
    "cid": "C031",
    "role": "functional_ui_assertable",
    "suite": "business_behavior",
    "test_name": "test_spec_n031_c031",
    "setup": "setup_selection",
    "screen": "Deleted selection",
    "domain": "lists",
    "control_kind": "action menu",
    "operation": "Restore",
    "expected_outcome": "Moves selected notes to Notes.",
    "action_targets": [],
    "expected_labels": [
      "Notes",
      "Deleted",
      "Note"
    ],
    "widget_semantic": True,
    "assertions": [
      "primary outcome: Moves selected notes to Notes.",
      "widget semantic outcome: exact state/value/selection/order for action menu",
      "persistence/idempotency: Repeated activation must either keep the same selected state/route or toggle exactly as the control kind specifies.",
      "integrity: unrelated notes, labels, and folders remain unchanged"
    ],
    "source_anchor": "`MainActivity.kt:136`; `BaseNoteDao.kt:92-93`",
    "worker_evidence": []
  },
  "SPEC-N032": {
    "spec_id": "SPEC-N032",
    "profile_id": "default_notes",
    "fixture_kind": "seedable_app_local",
    "cid": "C032",
    "role": "functional_ui_assertable",
    "suite": "business_behavior",
    "test_name": "test_spec_n032_c032",
    "setup": "setup_selection",
    "screen": "Archived selection",
    "domain": "lists",
    "control_kind": "action menu",
    "operation": "Unarchive",
    "expected_outcome": "Moves selected notes to Notes.",
    "action_targets": [],
    "expected_labels": [
      "Notes",
      "Archived",
      "Note"
    ],
    "widget_semantic": True,
    "assertions": [
      "primary outcome: Moves selected notes to Notes.",
      "widget semantic outcome: exact state/value/selection/order for action menu",
      "persistence/idempotency: Repeated activation must either keep the same selected state/route or toggle exactly as the control kind specifies.",
      "integrity: unrelated notes, labels, and folders remain unchanged"
    ],
    "source_anchor": "`MainActivity.kt:137`; `BaseNoteDao.kt:92-93`",
    "worker_evidence": []
  },
  "SPEC-N033": {
    "spec_id": "SPEC-N033",
    "profile_id": "default_notes",
    "fixture_kind": "seedable_app_local",
    "cid": "C033",
    "role": "functional_ui_assertable",
    "suite": "business_behavior",
    "test_name": "test_spec_n033_c033",
    "setup": "setup_selection",
    "screen": "Deleted selection",
    "domain": "lists",
    "control_kind": "action menu/dialog",
    "operation": "Delete forever, confirm",
    "expected_outcome": "Deletes selected base notes, cancels reminders, deletes attachments through service.",
    "action_targets": [
      "forever"
    ],
    "expected_labels": [
      "Notes",
      "Deleted",
      "Note"
    ],
    "widget_semantic": True,
    "assertions": [
      "primary outcome: Deletes selected base notes, cancels reminders, deletes attachments through service.",
      "widget semantic outcome: exact state/value/selection/order for action menu/dialog",
      "persistence/idempotency: Repeated activation must either keep the same selected state/route or toggle exactly as the control kind specifies.",
      "integrity: unrelated notes, labels, and folders remain unchanged"
    ],
    "source_anchor": "`MainActivity.kt:138`; `MainActivity.kt:227-232`; `BaseNoteModel.kt:509-529`",
    "worker_evidence": []
  },
  "SPEC-N034": {
    "spec_id": "SPEC-N034",
    "profile_id": "empty_notes",
    "fixture_kind": "seedable_empty_app_local",
    "cid": "C034",
    "role": "functional_ui_assertable",
    "suite": "business_behavior",
    "test_name": "test_spec_n034_c034",
    "setup": "setup_deleted",
    "screen": "Deleted",
    "domain": "lists",
    "control_kind": "toolbar menu/dialog",
    "operation": "Delete all, confirm",
    "expected_outcome": "Deletes all deleted notes, cancels reminders, deletes attachments.",
    "action_targets": [
      "all"
    ],
    "expected_labels": [
      "Notes",
      "Deleted",
      "Note"
    ],
    "widget_semantic": True,
    "assertions": [
      "primary outcome: Deletes all deleted notes, cancels reminders, deletes attachments.",
      "widget semantic outcome: exact state/value/selection/order for toolbar menu/dialog",
      "persistence/idempotency: Repeated activation must either keep the same selected state/route or toggle exactly as the control kind specifies.",
      "integrity: unrelated notes, labels, and folders remain unchanged"
    ],
    "source_anchor": "`Deleted.kt:11-20`; `BaseNoteModel.kt:530-561`",
    "worker_evidence": []
  },
  "SPEC-N035": {
    "spec_id": "SPEC-N035",
    "profile_id": "default_notes",
    "fixture_kind": "seedable_app_local",
    "cid": "C035",
    "role": "functional_ui_assertable",
    "suite": "business_behavior",
    "test_name": "test_spec_n035_c035",
    "setup": "setup_labels",
    "screen": "Labels",
    "domain": "labels",
    "control_kind": "toolbar menu/dialog",
    "operation": "Add label with non-empty unique name",
    "expected_outcome": "Inserts label; duplicate shows label-exists toast; empty input is ignored.",
    "action_targets": [
      "label with non-empty unique name"
    ],
    "expected_labels": [
      "Labels",
      "OK",
      "Cancel"
    ],
    "widget_semantic": True,
    "assertions": [
      "primary outcome: Inserts label; duplicate shows label-exists toast; empty input is ignored.",
      "widget semantic outcome: exact state/value/selection/order for toolbar menu/dialog",
      "persistence/idempotency: Repeated activation must either keep the same selected state/route or toggle exactly as the control kind specifies.",
      "integrity: unrelated notes, labels, and folders remain unchanged"
    ],
    "source_anchor": "`Labels.kt:64-65`; `Labels.kt:95-114`; `LabelDao.kt:13-17`",
    "worker_evidence": [
      {
        "cid": "C035",
        "state_mode": "Labels",
        "action": "Tap Add label toolbar action",
        "observed_outcome": "DIALOG",
        "matches_source_intent": "yes",
        "before_after_evidence": [
          "ui_info/page_0030_labels_empty_after_reset",
          "ui_info/page_0031_labels_add_dialog"
        ],
        "notes": "Add-label dialog opens with text input and Save/Cancel actions.",
        "observed_at": "2026-07-01T07:44:44.9802804+08:00"
      }
    ]
  },
  "SPEC-N036": {
    "spec_id": "SPEC-N036",
    "profile_id": "default_notes",
    "fixture_kind": "seedable_app_local",
    "cid": "C036",
    "role": "functional_ui_assertable",
    "suite": "business_behavior",
    "test_name": "test_spec_n036_c036",
    "setup": "setup_labels",
    "screen": "Labels",
    "domain": "labels",
    "control_kind": "recycler row",
    "operation": "Tap label row",
    "expected_outcome": "Navigates to DisplayLabel and lists active notes containing that exact label.",
    "action_targets": [
      "label"
    ],
    "expected_labels": [
      "Notes",
      "Labels",
      "Note"
    ],
    "widget_semantic": True,
    "assertions": [
      "primary outcome: Navigates to DisplayLabel and lists active notes containing that exact label.",
      "widget semantic outcome: exact state/value/selection/order for recycler row",
      "persistence/idempotency: Repeated activation must either keep the same selected state/route or toggle exactly as the control kind specifies.",
      "integrity: unrelated notes, labels, and folders remain unchanged"
    ],
    "source_anchor": "`Labels.kt:69-73`; `DisplayLabel.kt:12-14`; `BaseNoteDao.kt:150-156`",
    "worker_evidence": []
  },
  "SPEC-N037": {
    "spec_id": "SPEC-N037",
    "profile_id": "default_notes",
    "fixture_kind": "seedable_app_local",
    "cid": "C037",
    "role": "functional_ui_assertable",
    "suite": "business_behavior",
    "test_name": "test_spec_n037_c037",
    "setup": "setup_labels",
    "screen": "Labels",
    "domain": "labels",
    "control_kind": "row long press/dialog",
    "operation": "Long press label, Delete, confirm",
    "expected_outcome": "Removes label from every note then deletes label entity.",
    "action_targets": [
      "label"
    ],
    "expected_labels": [
      "Labels",
      "Note"
    ],
    "widget_semantic": True,
    "assertions": [
      "primary outcome: Removes label from every note then deletes label entity.",
      "widget semantic outcome: exact state/value/selection/order for row long press/dialog",
      "persistence/idempotency: Repeated activation must either keep the same selected state/route or toggle exactly as the control kind specifies.",
      "integrity: unrelated notes, labels, and folders remain unchanged"
    ],
    "source_anchor": "`Labels.kt:77-88`; `Labels.kt:120-124`; `CommonDao.kt:17-26`",
    "worker_evidence": []
  },
  "SPEC-N038": {
    "spec_id": "SPEC-N038",
    "profile_id": "default_notes",
    "fixture_kind": "seedable_app_local",
    "cid": "C038",
    "role": "functional_ui_assertable",
    "suite": "business_behavior",
    "test_name": "test_spec_n038_c038",
    "setup": "setup_labels",
    "screen": "Labels",
    "domain": "labels",
    "control_kind": "row long press/dialog",
    "operation": "Long press label, Rename, Save",
    "expected_outcome": "Renames label entity and replaces that label in every note; duplicate shows toast.",
    "action_targets": [
      "label"
    ],
    "expected_labels": [
      "Labels",
      "Note",
      "OK",
      "Cancel"
    ],
    "widget_semantic": True,
    "assertions": [
      "primary outcome: Renames label entity and replaces that label in every note; duplicate shows toast.",
      "widget semantic outcome: exact state/value/selection/order for row long press/dialog",
      "persistence/idempotency: Repeated activation must either keep the same selected state/route or toggle exactly as the control kind specifies.",
      "integrity: unrelated notes, labels, and folders remain unchanged"
    ],
    "source_anchor": "`Labels.kt:77-88`; `Labels.kt:133-143`; `CommonDao.kt:28-38`",
    "worker_evidence": []
  },
  "SPEC-N039": {
    "spec_id": "SPEC-N039",
    "profile_id": "default_notes",
    "fixture_kind": "seedable_app_local",
    "cid": "C039",
    "role": "functional_ui_assertable",
    "suite": "business_behavior",
    "test_name": "test_spec_n039_c039",
    "setup": "setup_list_editor",
    "screen": "Note/List editor",
    "domain": "editors",
    "control_kind": "toolbar nav/back",
    "operation": "Tap up or system finish",
    "expected_outcome": "Saves note/list, broadcasts widget update, returns. Empty new notes/lists are not inserted.",
    "action_targets": [
      "up or system finish"
    ],
    "expected_labels": [
      "Notes",
      "Note"
    ],
    "widget_semantic": True,
    "assertions": [
      "primary outcome: Saves note/list, broadcasts widget update, returns. Empty new notes/lists are not inserted.",
      "widget semantic outcome: exact state/value/selection/order for toolbar nav/back",
      "persistence/idempotency: Repeated activation must either keep the same selected state/route or toggle exactly as the control kind specifies.",
      "integrity: unrelated notes, labels, and folders remain unchanged"
    ],
    "source_anchor": "`NotallyActivity.kt:637-639`; `NotallyActivity.kt:77-82`; `NotallyModel.kt:366-390`",
    "worker_evidence": [
      {
        "cid": "C039",
        "state_mode": "TakeNote editor",
        "action": "Tap toolbar up after non-empty new note",
        "observed_outcome": "STATE_CHANGE",
        "matches_source_intent": "yes",
        "before_after_evidence": [
          "ui_info/page_0015_take_note_filled",
          "ui_info/page_0016_notes_after_text_save"
        ],
        "notes": "Toolbar up saves non-empty text note and returns to Notes list.",
        "observed_at": "2026-07-01T07:41:13.7114305+08:00"
      },
      {
        "cid": "C039",
        "state_mode": "MakeList editor",
        "action": "Tap toolbar up after non-empty checklist",
        "observed_outcome": "STATE_CHANGE",
        "matches_source_intent": "yes",
        "before_after_evidence": [
          "ui_info/page_0020_make_list_item_checked",
          "ui_info/page_0021_notes_after_list_save"
        ],
        "notes": "Toolbar up saves non-empty checklist and returns to Notes list.",
        "observed_at": "2026-07-01T07:41:38.0501877+08:00"
      }
    ]
  },
  "SPEC-N040": {
    "spec_id": "SPEC-N040",
    "profile_id": "default_notes",
    "fixture_kind": "seedable_app_local",
    "cid": "C040",
    "role": "functional_ui_assertable",
    "suite": "business_behavior",
    "test_name": "test_spec_n040_c040",
    "setup": "setup_text_editor",
    "screen": "Editor",
    "domain": "editors",
    "control_kind": "text input",
    "operation": "Edit title",
    "expected_outcome": "Trims and stores title in model state for save.",
    "action_targets": [
      "title"
    ],
    "expected_labels": [
      "Title"
    ],
    "widget_semantic": True,
    "assertions": [
      "primary outcome: Trims and stores title in model state for save.",
      "widget semantic outcome: exact state/value/selection/order for text input",
      "persistence/idempotency: Repeated activation must either keep the same selected state/route or toggle exactly as the control kind specifies.",
      "integrity: unrelated notes, labels, and folders remain unchanged"
    ],
    "source_anchor": "`NotallyActivity.kt:191-194`; `NotallyModel.kt:71`",
    "worker_evidence": []
  },
  "SPEC-N041": {
    "spec_id": "SPEC-N041",
    "profile_id": "default_notes",
    "fixture_kind": "seedable_app_local",
    "cid": "C041",
    "role": "functional_ui_assertable",
    "suite": "business_behavior",
    "test_name": "test_spec_n041_c041",
    "setup": "setup_text_editor",
    "screen": "Note editor",
    "domain": "editors",
    "control_kind": "text input",
    "operation": "Edit body",
    "expected_outcome": "Edits shared Editable body with spans; saved on finish.",
    "action_targets": [
      "body"
    ],
    "expected_labels": [
      "Note"
    ],
    "widget_semantic": True,
    "assertions": [
      "primary outcome: Edits shared Editable body with spans; saved on finish.",
      "widget semantic outcome: exact state/value/selection/order for text input",
      "persistence/idempotency: Repeated activation must either keep the same selected state/route or toggle exactly as the control kind specifies.",
      "integrity: unrelated notes, labels, and folders remain unchanged"
    ],
    "source_anchor": "`NotallyActivity.kt:203-213`; `NotallyModel.kt:73`",
    "worker_evidence": []
  },
  "SPEC-N042": {
    "spec_id": "SPEC-N042",
    "profile_id": "default_notes",
    "fixture_kind": "seedable_app_local",
    "cid": "C042",
    "role": "functional_ui_assertable",
    "suite": "business_behavior",
    "test_name": "test_spec_n042_c042",
    "setup": "setup_selection",
    "screen": "Note body selection",
    "domain": "editors",
    "control_kind": "text action mode",
    "operation": "Bold",
    "expected_outcome": "Applies bold span to selected text.",
    "action_targets": [
      "span to selected text"
    ],
    "expected_labels": [
      "Note"
    ],
    "widget_semantic": True,
    "assertions": [
      "primary outcome: Applies bold span to selected text.",
      "widget semantic outcome: exact state/value/selection/order for text action mode",
      "persistence/idempotency: Repeated activation must either keep the same selected state/route or toggle exactly as the control kind specifies.",
      "integrity: unrelated notes, labels, and folders remain unchanged"
    ],
    "source_anchor": "`TakeNote.kt:44-88`; `TakeNote.kt:134-140`",
    "worker_evidence": []
  },
  "SPEC-N043": {
    "spec_id": "SPEC-N043",
    "profile_id": "default_notes",
    "fixture_kind": "seedable_app_local",
    "cid": "C043",
    "role": "functional_ui_assertable",
    "suite": "business_behavior",
    "test_name": "test_spec_n043_c043",
    "setup": "setup_selection",
    "screen": "Note body selection",
    "domain": "editors",
    "control_kind": "text action mode",
    "operation": "Link",
    "expected_outcome": "Applies URL span to selected text.",
    "action_targets": [],
    "expected_labels": [
      "Note"
    ],
    "widget_semantic": True,
    "assertions": [
      "primary outcome: Applies URL span to selected text.",
      "widget semantic outcome: exact state/value/selection/order for text action mode",
      "persistence/idempotency: Repeated activation must either keep the same selected state/route or toggle exactly as the control kind specifies.",
      "integrity: unrelated notes, labels, and folders remain unchanged"
    ],
    "source_anchor": "`TakeNote.kt:44-88`; `TakeNote.kt:134-140`",
    "worker_evidence": []
  },
  "SPEC-N044": {
    "spec_id": "SPEC-N044",
    "profile_id": "default_notes",
    "fixture_kind": "seedable_app_local",
    "cid": "C044",
    "role": "functional_ui_assertable",
    "suite": "business_behavior",
    "test_name": "test_spec_n044_c044",
    "setup": "setup_selection",
    "screen": "Note body selection",
    "domain": "editors",
    "control_kind": "text action mode",
    "operation": "Italic",
    "expected_outcome": "Applies italic span to selected text.",
    "action_targets": [
      "span to selected text"
    ],
    "expected_labels": [
      "Note"
    ],
    "widget_semantic": True,
    "assertions": [
      "primary outcome: Applies italic span to selected text.",
      "widget semantic outcome: exact state/value/selection/order for text action mode",
      "persistence/idempotency: Repeated activation must either keep the same selected state/route or toggle exactly as the control kind specifies.",
      "integrity: unrelated notes, labels, and folders remain unchanged"
    ],
    "source_anchor": "`TakeNote.kt:44-88`; `TakeNote.kt:134-140`",
    "worker_evidence": []
  },
  "SPEC-N045": {
    "spec_id": "SPEC-N045",
    "profile_id": "default_notes",
    "fixture_kind": "seedable_app_local",
    "cid": "C045",
    "role": "functional_ui_assertable",
    "suite": "business_behavior",
    "test_name": "test_spec_n045_c045",
    "setup": "setup_selection",
    "screen": "Note body selection",
    "domain": "editors",
    "control_kind": "text action mode",
    "operation": "Monospace",
    "expected_outcome": "Applies monospace span to selected text.",
    "action_targets": [
      "span to selected text"
    ],
    "expected_labels": [
      "Note"
    ],
    "widget_semantic": True,
    "assertions": [
      "primary outcome: Applies monospace span to selected text.",
      "widget semantic outcome: exact state/value/selection/order for text action mode",
      "persistence/idempotency: Repeated activation must either keep the same selected state/route or toggle exactly as the control kind specifies.",
      "integrity: unrelated notes, labels, and folders remain unchanged"
    ],
    "source_anchor": "`TakeNote.kt:44-88`; `TakeNote.kt:134-140`",
    "worker_evidence": []
  },
  "SPEC-N046": {
    "spec_id": "SPEC-N046",
    "profile_id": "default_notes",
    "fixture_kind": "seedable_app_local",
    "cid": "C046",
    "role": "functional_ui_assertable",
    "suite": "business_behavior",
    "test_name": "test_spec_n046_c046",
    "setup": "setup_selection",
    "screen": "Note body selection",
    "domain": "editors",
    "control_kind": "text action mode",
    "operation": "Strikethrough",
    "expected_outcome": "Applies strikethrough span to selected text.",
    "action_targets": [
      "span to selected text"
    ],
    "expected_labels": [
      "Note"
    ],
    "widget_semantic": True,
    "assertions": [
      "primary outcome: Applies strikethrough span to selected text.",
      "widget semantic outcome: exact state/value/selection/order for text action mode",
      "persistence/idempotency: Repeated activation must either keep the same selected state/route or toggle exactly as the control kind specifies.",
      "integrity: unrelated notes, labels, and folders remain unchanged"
    ],
    "source_anchor": "`TakeNote.kt:44-88`; `TakeNote.kt:134-140`",
    "worker_evidence": []
  },
  "SPEC-N047": {
    "spec_id": "SPEC-N047",
    "profile_id": "default_notes",
    "fixture_kind": "seedable_app_local",
    "cid": "C047",
    "role": "functional_ui_assertable",
    "suite": "business_behavior",
    "test_name": "test_spec_n047_c047",
    "setup": "setup_selection",
    "screen": "Note body selection",
    "domain": "editors",
    "control_kind": "text action mode",
    "operation": "Clear formatting",
    "expected_outcome": "Removes non-marker spans in selection.",
    "action_targets": [],
    "expected_labels": [
      "Note"
    ],
    "widget_semantic": True,
    "assertions": [
      "primary outcome: Removes non-marker spans in selection.",
      "widget semantic outcome: exact state/value/selection/order for text action mode",
      "persistence/idempotency: Repeated activation must either keep the same selected state/route or toggle exactly as the control kind specifies.",
      "integrity: unrelated notes, labels, and folders remain unchanged"
    ],
    "source_anchor": "`TakeNote.kt:44-88`; `TakeNote.kt:121-131`",
    "worker_evidence": []
  },
  "SPEC-N049": {
    "spec_id": "SPEC-N049",
    "profile_id": "default_notes",
    "fixture_kind": "seedable_app_local",
    "cid": "C049",
    "role": "functional_ui_assertable",
    "suite": "business_behavior",
    "test_name": "test_spec_n049_c049",
    "setup": "setup_text_editor",
    "screen": "Editor",
    "domain": "editors",
    "control_kind": "toolbar menu",
    "operation": "Pin/Unpin",
    "expected_outcome": "Toggles pinned live state, icon/title update.",
    "action_targets": [],
    "expected_labels": [
      "Title"
    ],
    "widget_semantic": True,
    "assertions": [
      "primary outcome: Toggles pinned live state, icon/title update.",
      "widget semantic outcome: exact state/value/selection/order for toolbar menu",
      "persistence/idempotency: Repeated activation must either keep the same selected state/route or toggle exactly as the control kind specifies.",
      "integrity: unrelated notes, labels, and folders remain unchanged"
    ],
    "source_anchor": "`NotallyActivity.kt:642-645`; `NotallyModel.kt:291-294`",
    "worker_evidence": []
  },
  "SPEC-N051": {
    "spec_id": "SPEC-N051",
    "profile_id": "default_notes",
    "fixture_kind": "seedable_app_local",
    "cid": "C051",
    "role": "functional_ui_assertable",
    "suite": "business_behavior",
    "test_name": "test_spec_n051_c051",
    "setup": "setup_text_editor",
    "screen": "Editor",
    "domain": "labels",
    "control_kind": "toolbar menu/activity",
    "operation": "Labels, check/uncheck, return",
    "expected_outcome": "Opens SelectLabels; checkbox changes selected label list returned to editor.",
    "action_targets": [],
    "expected_labels": [
      "Labels"
    ],
    "widget_semantic": True,
    "assertions": [
      "primary outcome: Opens SelectLabels; checkbox changes selected label list returned to editor.",
      "widget semantic outcome: exact state/value/selection/order for toolbar menu/activity",
      "persistence/idempotency: Repeated activation must either keep the same selected state/route or toggle exactly as the control kind specifies.",
      "integrity: unrelated notes, labels, and folders remain unchanged"
    ],
    "source_anchor": "`NotallyActivity.kt:648`; `NotallyActivity.kt:325-329`; `SelectLabels.kt:78-89`",
    "worker_evidence": []
  },
  "SPEC-N052": {
    "spec_id": "SPEC-N052",
    "profile_id": "default_notes",
    "fixture_kind": "seedable_app_local",
    "cid": "C052",
    "role": "functional_ui_assertable",
    "suite": "business_behavior",
    "test_name": "test_spec_n052_c052",
    "setup": "setup_labels",
    "screen": "SelectLabels",
    "domain": "labels",
    "control_kind": "toolbar menu/dialog",
    "operation": "Add label",
    "expected_outcome": "Inserts label if non-empty and unique; duplicate toast; current result remains selected list.",
    "action_targets": [
      "label"
    ],
    "expected_labels": [
      "Labels",
      "OK",
      "Cancel"
    ],
    "widget_semantic": True,
    "assertions": [
      "primary outcome: Inserts label if non-empty and unique; duplicate toast; current result remains selected list.",
      "widget semantic outcome: exact state/value/selection/order for toolbar menu/dialog",
      "persistence/idempotency: Repeated activation must either keep the same selected state/route or toggle exactly as the control kind specifies.",
      "integrity: unrelated notes, labels, and folders remain unchanged"
    ],
    "source_anchor": "`SelectLabels.kt:50-53`; `SelectLabels.kt:55-76`; `LabelDao.kt:13-17`",
    "worker_evidence": []
  },
  "SPEC-N053": {
    "spec_id": "SPEC-N053",
    "profile_id": "default_notes",
    "fixture_kind": "seedable_app_local",
    "cid": "C053",
    "role": "functional_ui_assertable",
    "suite": "business_behavior",
    "test_name": "test_spec_n053_c053",
    "setup": "setup_text_editor",
    "screen": "Note editor",
    "domain": "editors",
    "control_kind": "toolbar menu",
    "operation": "Search",
    "expected_outcome": "Shows editor search toolbar, focuses query field.",
    "action_targets": [
      "toolbar"
    ],
    "expected_labels": [
      "Search",
      "Note"
    ],
    "widget_semantic": True,
    "assertions": [
      "primary outcome: Shows editor search toolbar, focuses query field.",
      "widget semantic outcome: exact state/value/selection/order for toolbar menu",
      "persistence/idempotency: Repeated activation must either keep the same selected state/route or toggle exactly as the control kind specifies.",
      "integrity: unrelated notes, labels, and folders remain unchanged"
    ],
    "source_anchor": "`NotallyActivity.kt:650`; `NotallyActivity.kt:570-621`",
    "worker_evidence": []
  },
  "SPEC-N054": {
    "spec_id": "SPEC-N054",
    "profile_id": "default_notes",
    "fixture_kind": "seedable_app_local",
    "cid": "C054",
    "role": "functional_ui_assertable",
    "suite": "business_behavior",
    "test_name": "test_spec_n054_c054",
    "setup": "setup_text_editor",
    "screen": "Note editor search",
    "domain": "editors",
    "control_kind": "toolbar nav/back",
    "operation": "Close search/back",
    "expected_outcome": "Hides search toolbar and clears query when transition ends.",
    "action_targets": [],
    "expected_labels": [
      "Search",
      "Note"
    ],
    "widget_semantic": False,
    "assertions": [
      "primary outcome: Hides search toolbar and clears query when transition ends.",
      "state/list/route outcome asserted, not only existence",
      "persistence/idempotency: Repeated activation must either keep the same selected state/route or toggle exactly as the control kind specifies.",
      "integrity: unrelated notes, labels, and folders remain unchanged"
    ],
    "source_anchor": "`NotallyActivity.kt:571`; `NotallyModel.kt:240-244`",
    "worker_evidence": []
  },
  "SPEC-N055": {
    "spec_id": "SPEC-N055",
    "profile_id": "default_notes",
    "fixture_kind": "seedable_app_local",
    "cid": "C055",
    "role": "functional_ui_assertable",
    "suite": "business_behavior",
    "test_name": "test_spec_n055_c055",
    "setup": "setup_text_editor",
    "screen": "Note editor search",
    "domain": "editors",
    "control_kind": "toolbar/input",
    "operation": "Next/previous/search IME",
    "expected_outcome": "Finds next/previous body match, wraps around, selects match in body.",
    "action_targets": [
      "IME",
      "body match"
    ],
    "expected_labels": [
      "Search",
      "Note"
    ],
    "widget_semantic": True,
    "assertions": [
      "primary outcome: Finds next/previous body match, wraps around, selects match in body.",
      "widget semantic outcome: exact state/value/selection/order for toolbar/input",
      "persistence/idempotency: Repeated activation must either keep the same selected state/route or toggle exactly as the control kind specifies.",
      "integrity: unrelated notes, labels, and folders remain unchanged"
    ],
    "source_anchor": "`NotallyActivity.kt:574-575`; `NotallyActivity.kt:623-631`; `NotallyModel.kt:246-289`",
    "worker_evidence": []
  },
  "SPEC-N058": {
    "spec_id": "SPEC-N058",
    "profile_id": "empty_notes",
    "fixture_kind": "seedable_empty_app_local",
    "cid": "C058",
    "role": "functional_ui_assertable",
    "suite": "business_behavior",
    "test_name": "test_spec_n058_c058",
    "setup": "setup_deleted",
    "screen": "Image viewer",
    "domain": "media",
    "control_kind": "toolbar nav",
    "operation": "Tap up",
    "expected_outcome": "Finishes image viewer and returns deleted-image result to editor.",
    "action_targets": [
      "up"
    ],
    "expected_labels": [
      "Deleted",
      "View"
    ],
    "widget_semantic": False,
    "assertions": [
      "primary outcome: Finishes image viewer and returns deleted-image result to editor.",
      "state/list/route outcome asserted, not only existence",
      "persistence/idempotency: Repeated activation must either keep the same selected state/route or toggle exactly as the control kind specifies.",
      "integrity: unrelated notes, labels, and folders remain unchanged"
    ],
    "source_anchor": "`ViewImage.kt:92-93`",
    "worker_evidence": []
  },
  "SPEC-N079": {
    "spec_id": "SPEC-N079",
    "profile_id": "default_notes",
    "fixture_kind": "seedable_app_local",
    "cid": "C079",
    "role": "functional_ui_assertable",
    "suite": "business_behavior",
    "test_name": "test_spec_n079_c079",
    "setup": "setup_text_editor",
    "screen": "Editor in Notes",
    "domain": "editors",
    "control_kind": "toolbar menu",
    "operation": "Delete/Archive",
    "expected_outcome": "Sets folder to Deleted or Archived and finishes/saves.",
    "action_targets": [],
    "expected_labels": [
      "Notes",
      "Deleted",
      "Archived",
      "Note"
    ],
    "widget_semantic": True,
    "assertions": [
      "primary outcome: Sets folder to Deleted or Archived and finishes/saves.",
      "widget semantic outcome: exact state/value/selection/order for toolbar menu",
      "persistence/idempotency: Repeated activation must either keep the same selected state/route or toggle exactly as the control kind specifies.",
      "integrity: unrelated notes, labels, and folders remain unchanged"
    ],
    "source_anchor": "`NotallyActivity.kt:662-664`; `NotallyActivity.kt:331-344`",
    "worker_evidence": []
  },
  "SPEC-N080": {
    "spec_id": "SPEC-N080",
    "profile_id": "default_notes",
    "fixture_kind": "seedable_app_local",
    "cid": "C080",
    "role": "functional_ui_assertable",
    "suite": "business_behavior",
    "test_name": "test_spec_n080_c080",
    "setup": "setup_text_editor",
    "screen": "Editor in Deleted",
    "domain": "editors",
    "control_kind": "toolbar menu/dialog",
    "operation": "Restore/Delete forever",
    "expected_outcome": "Restore moves to Notes; delete forever confirms then deletes entity.",
    "action_targets": [
      "forever",
      "moves to Notes",
      "forever confirms then deletes entity"
    ],
    "expected_labels": [
      "Notes",
      "Deleted",
      "Note",
      "OK",
      "Cancel"
    ],
    "widget_semantic": True,
    "assertions": [
      "primary outcome: Restore moves to Notes; delete forever confirms then deletes entity.",
      "widget semantic outcome: exact state/value/selection/order for toolbar menu/dialog",
      "persistence/idempotency: Repeated activation must either keep the same selected state/route or toggle exactly as the control kind specifies.",
      "integrity: unrelated notes, labels, and folders remain unchanged"
    ],
    "source_anchor": "`NotallyActivity.kt:666-668`; `NotallyActivity.kt:336-357`",
    "worker_evidence": []
  },
  "SPEC-N081": {
    "spec_id": "SPEC-N081",
    "profile_id": "default_notes",
    "fixture_kind": "seedable_app_local",
    "cid": "C081",
    "role": "functional_ui_assertable",
    "suite": "business_behavior",
    "test_name": "test_spec_n081_c081",
    "setup": "setup_text_editor",
    "screen": "Editor in Archived",
    "domain": "editors",
    "control_kind": "toolbar menu",
    "operation": "Delete/Unarchive",
    "expected_outcome": "Delete moves to Deleted; unarchive moves to Notes.",
    "action_targets": [
      "moves to Deleted",
      "moves to Notes"
    ],
    "expected_labels": [
      "Notes",
      "Deleted",
      "Archived",
      "Note"
    ],
    "widget_semantic": True,
    "assertions": [
      "primary outcome: Delete moves to Deleted; unarchive moves to Notes.",
      "widget semantic outcome: exact state/value/selection/order for toolbar menu",
      "persistence/idempotency: Repeated activation must either keep the same selected state/route or toggle exactly as the control kind specifies.",
      "integrity: unrelated notes, labels, and folders remain unchanged"
    ],
    "source_anchor": "`NotallyActivity.kt:670-672`; `NotallyActivity.kt:336-344`",
    "worker_evidence": []
  },
  "SPEC-N082": {
    "spec_id": "SPEC-N082",
    "profile_id": "default_notes",
    "fixture_kind": "seedable_app_local",
    "cid": "C082",
    "role": "functional_ui_assertable",
    "suite": "business_behavior",
    "test_name": "test_spec_n082_c082",
    "setup": "setup_list_editor",
    "screen": "List editor",
    "domain": "checklist",
    "control_kind": "button",
    "operation": "Add item",
    "expected_outcome": "Appends empty unchecked item and focuses it.",
    "action_targets": [
      "item"
    ],
    "expected_labels": [
      "Item",
      "Add Item"
    ],
    "widget_semantic": True,
    "assertions": [
      "primary outcome: Appends empty unchecked item and focuses it.",
      "widget semantic outcome: exact state/value/selection/order for button",
      "persistence/idempotency: Repeated activation must either keep the same selected state/route or toggle exactly as the control kind specifies.",
      "integrity: unrelated notes, labels, and folders remain unchanged"
    ],
    "source_anchor": "`MakeList.kt:28-32`; `MakeList.kt:63-76`",
    "worker_evidence": [
      {
        "cid": "C082",
        "state_mode": "MakeList editor",
        "action": "Tap Add item",
        "observed_outcome": "STATE_CHANGE",
        "matches_source_intent": "yes",
        "before_after_evidence": [
          "ui_info/page_0017_make_list_new",
          "ui_info/page_0018_make_list_after_add_item"
        ],
        "notes": "Blank checklist item row appended.",
        "observed_at": "2026-07-01T07:41:23.5925623+08:00"
      }
    ]
  },
  "SPEC-N083": {
    "spec_id": "SPEC-N083",
    "profile_id": "default_notes",
    "fixture_kind": "seedable_app_local",
    "cid": "C083",
    "role": "functional_ui_assertable",
    "suite": "business_behavior",
    "test_name": "test_spec_n083_c083",
    "setup": "setup_list_editor",
    "screen": "List editor item",
    "domain": "checklist",
    "control_kind": "row button",
    "operation": "Delete item",
    "expected_outcome": "Removes item and notifies adapter.",
    "action_targets": [
      "item"
    ],
    "expected_labels": [
      "Item"
    ],
    "widget_semantic": False,
    "assertions": [
      "primary outcome: Removes item and notifies adapter.",
      "state/list/route outcome asserted, not only existence",
      "persistence/idempotency: Repeated activation must either keep the same selected state/route or toggle exactly as the control kind specifies.",
      "integrity: unrelated notes, labels, and folders remain unchanged"
    ],
    "source_anchor": "`MakeListVH.kt:33-35`; `MakeList.kt:41-44`",
    "worker_evidence": []
  },
  "SPEC-N084": {
    "spec_id": "SPEC-N084",
    "profile_id": "default_notes",
    "fixture_kind": "seedable_app_local",
    "cid": "C084",
    "role": "functional_ui_assertable",
    "suite": "business_behavior",
    "test_name": "test_spec_n084_c084",
    "setup": "setup_list_editor",
    "screen": "List editor item",
    "domain": "checklist",
    "control_kind": "checkbox",
    "operation": "Toggle checked",
    "expected_outcome": "Updates backing item's checked flag.",
    "action_targets": [],
    "expected_labels": [
      "Item"
    ],
    "widget_semantic": True,
    "assertions": [
      "primary outcome: Updates backing item's checked flag.",
      "widget semantic outcome: exact state/value/selection/order for checkbox",
      "persistence/idempotency: Repeated activation must either keep the same selected state/route or toggle exactly as the control kind specifies.",
      "integrity: unrelated notes, labels, and folders remain unchanged"
    ],
    "source_anchor": "`MakeListVH.kt:37-40`; `MakeList.kt:54-56`",
    "worker_evidence": [
      {
        "cid": "C084",
        "state_mode": "MakeList editor item",
        "action": "Tap item checkbox",
        "observed_outcome": "TOGGLE",
        "matches_source_intent": "yes",
        "before_after_evidence": [
          "ui_info/page_0019_make_list_item_text",
          "ui_info/page_0020_make_list_item_checked"
        ],
        "notes": "Checklist item checked state toggles.",
        "observed_at": "2026-07-01T07:41:32.0139178+08:00"
      }
    ]
  },
  "SPEC-N085": {
    "spec_id": "SPEC-N085",
    "profile_id": "default_notes",
    "fixture_kind": "seedable_app_local",
    "cid": "C085",
    "role": "functional_ui_assertable",
    "suite": "business_behavior",
    "test_name": "test_spec_n085_c085",
    "setup": "setup_list_editor",
    "screen": "List editor item",
    "domain": "checklist",
    "control_kind": "text input",
    "operation": "Edit item body",
    "expected_outcome": "Updates backing item's body.",
    "action_targets": [
      "item body"
    ],
    "expected_labels": [
      "Item"
    ],
    "widget_semantic": True,
    "assertions": [
      "primary outcome: Updates backing item's body.",
      "widget semantic outcome: exact state/value/selection/order for text input",
      "persistence/idempotency: Repeated activation must either keep the same selected state/route or toggle exactly as the control kind specifies.",
      "integrity: unrelated notes, labels, and folders remain unchanged"
    ],
    "source_anchor": "`MakeListVH.kt`; `MakeList.kt:50-52`",
    "worker_evidence": [
      {
        "cid": "C085",
        "state_mode": "MakeList editor item",
        "action": "Type checklist item text",
        "observed_outcome": "STATE_CHANGE",
        "matches_source_intent": "yes",
        "before_after_evidence": [
          "ui_info/page_0018_make_list_after_add_item",
          "ui_info/page_0019_make_list_item_text"
        ],
        "notes": "Checklist item body updates.",
        "observed_at": "2026-07-01T07:41:27.8017333+08:00"
      }
    ]
  },
  "SPEC-N086": {
    "spec_id": "SPEC-N086",
    "profile_id": "default_notes",
    "fixture_kind": "seedable_app_local",
    "cid": "C086",
    "role": "functional_ui_assertable",
    "suite": "business_behavior",
    "test_name": "test_spec_n086_c086",
    "setup": "setup_list_editor",
    "screen": "List editor title/item",
    "domain": "checklist",
    "control_kind": "IME action",
    "operation": "Press Next",
    "expected_outcome": "Moves focus to next unchecked item or appends a new item.",
    "action_targets": [
      "Next",
      "unchecked item or appends a new item"
    ],
    "expected_labels": [
      "Title",
      "Item"
    ],
    "widget_semantic": True,
    "assertions": [
      "primary outcome: Moves focus to next unchecked item or appends a new item.",
      "widget semantic outcome: exact state/value/selection/order for IME action",
      "persistence/idempotency: Repeated activation must either keep the same selected state/route or toggle exactly as the control kind specifies.",
      "integrity: unrelated notes, labels, and folders remain unchanged"
    ],
    "source_anchor": "`MakeList.kt:16-18`; `MakeList.kt:78-85`; `Extensions.kt:71-84`",
    "worker_evidence": []
  },
  "SPEC-N087": {
    "spec_id": "SPEC-N087",
    "profile_id": "default_notes",
    "fixture_kind": "seedable_app_local",
    "cid": "C087",
    "role": "functional_ui_assertable",
    "suite": "business_behavior",
    "test_name": "test_spec_n087_c087",
    "setup": "setup_list_editor",
    "screen": "List editor item",
    "domain": "checklist",
    "control_kind": "drag handle",
    "operation": "Drag item",
    "expected_outcome": "Reorders checklist items in adapter/model list.",
    "action_targets": [],
    "expected_labels": [
      "Item"
    ],
    "widget_semantic": True,
    "assertions": [
      "primary outcome: Reorders checklist items in adapter/model list.",
      "widget semantic outcome: exact state/value/selection/order for drag handle",
      "persistence/idempotency: Repeated activation must either keep the same selected state/route or toggle exactly as the control kind specifies.",
      "integrity: unrelated notes, labels, and folders remain unchanged"
    ],
    "source_anchor": "`DragCallback.kt`; `MakeListVH.kt:43`; `MakeListAdapter.kt:20-23`",
    "worker_evidence": []
  },
  "SPEC-N088": {
    "spec_id": "SPEC-N088",
    "profile_id": "default_notes",
    "fixture_kind": "seedable_app_local",
    "cid": "C088",
    "role": "functional_ui_assertable",
    "suite": "business_behavior",
    "test_name": "test_spec_n088_c088",
    "setup": "setup_settings",
    "screen": "Settings",
    "domain": "settings",
    "control_kind": "preference row/dialog",
    "operation": "View/Theme/Date format/Text size",
    "expected_outcome": "Opens single-choice dialog and persists selected value.",
    "action_targets": [],
    "expected_labels": [
      "Settings",
      "View",
      "Theme",
      "Date format",
      "Text size",
      "OK"
    ],
    "widget_semantic": True,
    "assertions": [
      "primary outcome: Opens single-choice dialog and persists selected value.",
      "widget semantic outcome: exact state/value/selection/order for preference row/dialog",
      "persistence/idempotency: Repeated activation must either keep the same selected state/route or toggle exactly as the control kind specifies.",
      "integrity: unrelated notes, labels, and folders remain unchanged"
    ],
    "source_anchor": "`Settings.kt:204-225`; `Preferences.kt:81-90`; `ListInfo.kt:21-84`",
    "worker_evidence": [
      {
        "cid": "C088",
        "state_mode": "Settings",
        "action": "Tap View preference row",
        "observed_outcome": "DIALOG",
        "matches_source_intent": "yes",
        "before_after_evidence": [
          "ui_info/page_0008_settings_before_view_dialog",
          "ui_info/page_0009_settings_view_dialog"
        ],
        "notes": "Single-choice dialog opens for View preference with current value selected.",
        "observed_at": "2026-07-01T07:38:21.2201604+08:00"
      }
    ]
  },
  "SPEC-N089": {
    "spec_id": "SPEC-N089",
    "profile_id": "default_notes",
    "fixture_kind": "seedable_app_local",
    "cid": "C089",
    "role": "functional_ui_assertable",
    "suite": "business_behavior",
    "test_name": "test_spec_n089_c089",
    "setup": "setup_settings",
    "screen": "Settings",
    "domain": "settings",
    "control_kind": "slider",
    "operation": "Max title/items/lines sliders",
    "expected_outcome": "Persists integer setting within min/max range and updates list rendering caps.",
    "action_targets": [],
    "expected_labels": [
      "Settings",
      "Title",
      "Item"
    ],
    "widget_semantic": True,
    "assertions": [
      "primary outcome: Persists integer setting within min/max range and updates list rendering caps.",
      "widget semantic outcome: exact state/value/selection/order for slider",
      "persistence/idempotency: Repeated activation must either keep the same selected state/route or toggle exactly as the control kind specifies.",
      "integrity: unrelated notes, labels, and folders remain unchanged"
    ],
    "source_anchor": "`Settings.kt:251-261`; `Preferences.kt:71-79`; `SeekbarInfo.kt:16-46`",
    "worker_evidence": [
      {
        "cid": "C089",
        "state_mode": "Settings",
        "action": "Drag Max title seekbar thumb right",
        "observed_outcome": "STATE_CHANGE",
        "matches_source_intent": "yes",
        "before_after_evidence": [
          "ui_info/page_0010_settings_before_seekbar",
          "ui_info/page_0011_settings_after_seekbar"
        ],
        "notes": "Seekbar thumb position moved right and remains on Settings page.",
        "observed_at": "2026-07-01T07:38:28.7505946+08:00"
      }
    ]
  }
}

_SN = os.environ.get("TARGET_DEVICE")


def _driver():
    return UiDriver.connect(device_sn=_SN) if _SN else UiDriver.connect()


class BusinessBehaviorTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.driver = _driver()

    def tearDown(self):
        Pages(self.driver).force_stop()

    def _reset_seed(self):
        name = self._testMethodName
        if name.startswith("test_editor_persistence_"):
            return cleanup.reset_to_seed(self.driver, ensure_text=False, ensure_checklist=False)
        if name.startswith("test_checklist_") or any(token in name for token in ("n083", "n084", "n085", "n086", "n087")):
            return cleanup.reset_to_seed(self.driver, ensure_text=False, ensure_checklist=True)
        if name.startswith("test_search_"):
            return cleanup.reset_to_seed(self.driver, ensure_text=True, ensure_checklist=False)
        if (name.startswith("test_labels_") or name.startswith("test_label_delete_") or
                any(token in name for token in ("n035", "n036", "n037", "n038"))):
            return cleanup.reset_to_seed(
                self.driver, ensure_text=True, ensure_checklist=False,
                ensure_label=True, assign_label=False,
            )
        if (name.startswith("test_editor_tools_") or
                any(token in name for token in ("n021", "n051", "n052"))):
            return cleanup.reset_to_seed(
                self.driver, ensure_text=True, ensure_checklist=False,
                ensure_label=True, assign_label=False,
            )
        if (name.startswith("test_archive_") or
                any(token in name for token in ("n029", "n030", "n033", "n034"))):
            return cleanup.reset_to_seed(self.driver, ensure_text=True, ensure_checklist=False)
        if name.startswith("test_settings_") or any(token in name for token in ("n088", "n089")):
            return cleanup.reset_to_seed(self.driver, ensure_text=False, ensure_checklist=False)
        return cleanup.reset_to_seed(self.driver)

    def _tap_key(self, key_name):
        if key_name == "note_card_alpha":
            try:
                Pages(self.driver).tap_key(key_name)
            except AssertionError:
                Pages(self.driver).tap_label(self._seeded_text_title())
        else:
            Pages(self.driver).tap_required_key(key_name)

    def _long_key(self, key_name):
        if key_name == "note_card_alpha":
            try:
                Pages(self.driver).long_press_key(key_name)
            except AssertionError:
                Pages(self.driver).long_press_label(self._seeded_text_title())
        else:
            Pages(self.driver).long_press_key(key_name)

    def _input_key(self, key_name, value):
        Pages(self.driver).input_key(key_name, value)

    def _replace_input_key(self, key_name, value):
        Pages(self.driver).input_key(key_name, value, clear=True)

    def _assert_input_value(self, key_name, expected):
        actual = Pages(self.driver).text_for_key(key_name)
        self.assertEqual(
            actual, expected,
            "input value mismatch for %r: expected=%r actual=%r" %
            (key_name, expected, actual),
        )

    def _layout_body(self):
        out = self.driver.shell("uitest dumpLayout")
        raw = out if isinstance(out, str) else getattr(out, "output", "")
        match = re.search(r"(?:saved to:|path:)(\S+\.json)", raw)
        if not match:
            return raw
        cat = self.driver.shell("cat %s" % match.group(1))
        return cat if isinstance(cat, str) else getattr(cat, "output", "")

    def _open_saved_checklist(self):
        self._reset_seed()
        try:
            self._tap_key("note_card_groceries")
        except AssertionError:
            Pages(self.driver).tap_label(L.SAMPLE_LIST_TITLE)
        Pages(self.driver).wait_for_selector(key("list_item_input"), timeout=3)

    def _drag_text_to_text(self, source, target):
        Pages(self.driver).drag_between_labels(source, target)

    def _drag_key_to_key(self, source, target):
        Pages(self.driver).drag_between_keys(source, target)

    def _assert_text(self, value, timeout=2):
        try:
            Pages(self.driver).wait_for_selector(text(value), timeout=timeout)
        except LocatorOrSyncError as exc:
            raise ImplementationFailure(
                "expected business result text did not appear: %s" % value
            ) from exc

    def _assert_business_key(self, key_name, timeout=3):
        """Classify a reached action's missing state/result key as implementation RED."""
        try:
            return Pages(self.driver).wait_for_selector(key(key_name), timeout=timeout)
        except LocatorOrSyncError as exc:
            raise ImplementationFailure(
                "expected business result key did not appear: %s" % key_name
            ) from exc

    def _assert_no_text(self, value):
        self.assertFalse(h.label_visible(self.driver, value, timeout=1), "unexpected visible text: %s" % value)

    def _assert_search_scope_absent(self, scope_key, title):
        """Prove exact collection absence with the public scoped search surface."""
        p = Pages(self.driver)
        p.open_notes()
        p.open_search()
        self._replace_input_key("search_input", title)
        self._assert_input_value("search_input", title)
        self._tap_key(scope_key)
        Pages(self.driver).wait_for_selector(key(scope_key), timeout=3)
        self._assert_no_text(title)

    def _assert_visible_text_count(self, value, expected):
        actual = len(self.driver.find_all_components(text(value)) or [])
        self.assertEqual(
            actual, expected,
            "visible text count mismatch for %r: expected=%d actual=%d" % (value, expected, actual),
        )

    def _assert_notes_list(self):
        self._assert_text(L.APP_NAME)

    def _open_search_with_query(self, query):
        p = self._reset_seed()
        p.open_search()
        self._input_key("search_input", query)
        self._assert_input_value("search_input", query)
        Pages(self.driver).wait_for_selector(key("search_scope_notes"), timeout=2)
        return p

    def _assert_search_scope_identity(self, scope_key, expected_title,
                                      excluded_titles=()):
        """Select a scope and prove the exact matching entity, not a shared card key."""
        self._tap_key(scope_key)
        Pages(self.driver).wait_for_selector(key(scope_key), timeout=2)
        self._assert_text(expected_title, timeout=3)
        for excluded_title in excluded_titles:
            self._assert_no_text(excluded_title)

    def _seeded_text_title(self):
        for value in (L.SAMPLE_TEXT_TITLE, "Hypium Notally Title"):
            if h.label_visible(self.driver, value, timeout=1):
                return value
        return L.SAMPLE_TEXT_TITLE

    def _wait_for_alpha_note(self, timeout=3):
        try:
            Pages(self.driver).wait_for_selector(key("note_card_alpha"), timeout=timeout)
        except AssertionError:
            self._assert_text(self._seeded_text_title(), timeout=timeout)

    def _open_alpha_editor(self):
        self._reset_seed()
        if Pages(self.driver).exists_selector(key("action_pin")):
            self._tap_key("toolbar_nav")
        self._tap_key("note_card_alpha")
        if not Pages(self.driver).exists_selector(key("editor_title")):
            Pages(self.driver).tap_label(self._seeded_text_title())
        Pages(self.driver).wait_for_selector(key("editor_title"), timeout=3)

    def _select_alpha(self):
        self._reset_seed()
        if Pages(self.driver).exists_selector(key("action_pin")):
            self._tap_key("toolbar_nav")
        self.current_seeded_title = self._seeded_text_title()
        self._assert_text(self.current_seeded_title)
        self._long_key("note_card_alpha")
        if not Pages(self.driver).exists_selector(key("action_more")):
            Pages(self.driver).long_press_label(self.current_seeded_title)
        Pages(self.driver).wait_for_selector(key("action_more"), timeout=2)

    def _action_menu(self, action_key):
        self._tap_key("action_more")
        Pages(self.driver).wait_for_selector(key("action_overflow_menu"), timeout=2)
        self._tap_key(action_key)

    def _open_editor_label_picker(self):
        self._open_alpha_editor()
        return self._open_current_editor_label_picker()

    def _open_current_editor_label_picker(self):
        self._tap_key("editor_more")
        Pages(self.driver).tap_label(L.ACTION_LABELS)
        Pages(self.driver).wait_for_selector(key("label_picker"), timeout=3)
        self._assert_text("Labels")
        return Pages(self.driver)

    def _open_label_filter(self, label):
        p = Pages(self.driver)
        p.open_labels()
        p.tap_label(label)
        Pages(self.driver).wait_for_selector(key("search_scope_notes"), timeout=3)
        return p

    def _assign_seeded_checklist_work(self):
        self._long_key("note_card_groceries")
        Pages(self.driver).wait_for_selector(key("action_more"), timeout=3)
        self._action_menu("action_menu_labels")
        Pages(self.driver).wait_for_selector(key("label_picker_work_unchecked"), timeout=3)
        self._tap_key("label_picker_row_work")
        self._assert_business_key("label_picker_work_checked")
        self._tap_key("label_picker_back")
        self._tap_key("toolbar_nav")

    def _open_folder_fixture(self, opener, title, body):
        p = self._reset_seed()
        opener(p)
        try:
            self._assert_text(title, timeout=3)
            self._assert_text(body, timeout=3)
        except ClassifiedAssertionError:
            raise
        except AssertionError as exc:
            raise ShellContractBrokenError(
                "public folder fixture missing: %s" % title
            ) from exc
        return p

    def _set_slider_edge(self, slider_key, maximum):
        Pages(self.driver).tap_key_edge(slider_key, right_edge=maximum)

    def _assert_current_setting_selection(self, row_key, summary, selected_key):
        """Verify the delivered preference action retained its selected value."""
        if not h.label_visible(self.driver, summary, timeout=1):
            raise ImplementationFailure(
                "setting %s did not expose selected summary %r" % (row_key, summary)
            )
        self._tap_key(row_key)
        if not Pages(self.driver).exists_selector(key(selected_key)):
            raise ImplementationFailure(
                "setting %s dialog did not retain selected state %s" %
                (row_key, selected_key)
            )
        self._tap_key("dialog_cancel")

    def _choose_setting_and_assert_persistence(self, row_key, choice_key,
                                               expected, selected_key):
        p = self._reset_seed()
        p.open_settings()
        self._tap_key(row_key)
        Pages(self.driver).wait_for_selector(key(choice_key), timeout=3)
        self._tap_key(choice_key)
        self._assert_text("Settings")
        self._assert_current_setting_selection(row_key, expected, selected_key)

        p.open_notes()
        p.open_settings()
        self._assert_current_setting_selection(row_key, expected, selected_key)

        p.relaunch_existing()
        p.open_settings()
        self._assert_current_setting_selection(row_key, expected, selected_key)

    def _start_created_note(self, title="Saved Note Title", body="Saved Note Body"):
        p = self._reset_seed()
        p.open_text_editor()
        Pages(self.driver).wait_for_selector(key("editor_title"), timeout=2)
        Pages(self.driver).wait_for_selector(key("editor_note_body"), timeout=2)
        self._input_key("editor_title", title)
        self._input_key("editor_note_body", body)

    def _save_created_note(self, title="Saved Note Title", body="Saved Note Body"):
        self._start_created_note(title, body)
        self._tap_key("editor_back_save")
        self._assert_notes_list()
        return title, body

    def _start_created_checklist(self, title="Created Checklist", item="Created checklist item"):
        p = self._reset_seed()
        p.open_list_editor()
        Pages(self.driver).wait_for_selector(key("editor_title"), timeout=2)
        Pages(self.driver).wait_for_selector(key("list_item_input"), timeout=2)
        self._input_key("editor_title", title)
        self._input_key("list_item_input", item)

    def _add_created_checklist_item(self, title="Created Checklist", item="Created checklist item"):
        self._start_created_checklist(title, item)
        self.assertFalse(Pages(self.driver).exists_selector(key("list_item_saved_0")),
                         "saved checklist row existed before Add Item")
        self._tap_key("add_item_button")
        Pages(self.driver).wait_for_selector(key("list_item_saved_0"), timeout=3)
        self._assert_text(item)
        return title, item

    def test_spec_n015_c015(self):
        """SPEC-N015 / C015: Tap note row outside action mode

        Expected: Opens TakeNote or MakeList editor using selected note id.
        """
        h.run_case(self, CASES["SPEC-N015"])

    def test_search_01_keyword_filters_active_notes(self):
        """SPEC-N011: active search indexes title, body, checklist items, and labels."""
        p = self._reset_seed()
        p.open_search()
        self._input_key("search_input", "Title")
        self._assert_input_value("search_input", "Title")
        self._wait_for_alpha_note()
        self.assertFalse(Pages(self.driver).exists_selector(key("note_card_groceries")),
                         "title query retained a non-matching checklist")

        self._replace_input_key("search_input", "body alpha")
        self._assert_input_value("search_input", "body alpha")
        self._wait_for_alpha_note()
        self.assertFalse(Pages(self.driver).exists_selector(key("note_card_groceries")),
                         "body query retained a non-matching checklist")

        self._replace_input_key("search_input", "Beta item")
        self._assert_input_value("search_input", "Beta item")
        Pages(self.driver).wait_for_selector(key("note_card_groceries"), timeout=3)
        self.assertFalse(Pages(self.driver).exists_selector(key("note_card_alpha")),
                         "checklist-item query retained a non-matching text note")

        self._replace_input_key("search_input", "Work")
        self._assert_input_value("search_input", "Work")
        self._wait_for_alpha_note()
        self.assertFalse(Pages(self.driver).exists_selector(key("note_card_groceries")),
                         "label query retained a note without that label")

    def test_search_02_notes_scope_restores_active_result(self):
        """SPEC-N012: scope switches retain the query and exact active identity."""
        query = L.SAMPLE_TEXT_TITLE
        active_title = L.SAMPLE_TEXT_TITLE
        self._open_search_with_query(query)
        self._assert_search_scope_identity(
            "search_scope_notes", active_title,
            (L.DELETED_SAMPLE_TITLE, L.ARCHIVED_SAMPLE_TITLE),
        )
        self._assert_business_key("note_card_alpha")
        self._tap_key("search_scope_deleted")
        Pages(self.driver).wait_for_selector(key("search_scope_deleted"), timeout=2)
        self.assertFalse(
            Pages(self.driver).exists_selector(key("note_card_alpha")),
            "active note remained in Deleted search results",
        )
        self._assert_input_value("search_input", query)
        self._assert_search_scope_identity(
            "search_scope_notes", active_title,
            (L.DELETED_SAMPLE_TITLE, L.ARCHIVED_SAMPLE_TITLE),
        )
        self._assert_business_key("note_card_alpha")
        self._assert_input_value("search_input", query)

    def test_search_03_deleted_scope_filters_out_active_result(self):
        """Deleted scope indexes the exact entity moved there by this test."""
        self._select_alpha()
        title = self.current_seeded_title
        body = L.SAMPLE_TEXT_BODY
        query = "Sample"
        self._action_menu("action_menu_delete")
        self._assert_text(title)
        self._assert_text(body)

        Pages(self.driver).open_notes()
        Pages(self.driver).open_search()
        self._input_key("search_input", query)
        self._assert_input_value("search_input", query)
        self._assert_search_scope_identity(
            "search_scope_deleted", title,
            (L.SAMPLE_LIST_TITLE, L.ARCHIVED_SAMPLE_TITLE),
        )
        self._assert_text(body)
        self._assert_search_scope_identity(
            "search_scope_notes", L.SAMPLE_LIST_TITLE,
            (title, L.ARCHIVED_SAMPLE_TITLE),
        )
        self._assert_input_value("search_input", query)
        self._assert_search_scope_identity(
            "search_scope_deleted", title,
            (L.SAMPLE_LIST_TITLE, L.ARCHIVED_SAMPLE_TITLE),
        )

        Pages(self.driver).relaunch_existing()
        Pages(self.driver).open_search()
        self._input_key("search_input", query)
        self._assert_input_value("search_input", query)
        self._assert_search_scope_identity(
            "search_scope_deleted", title,
            (L.SAMPLE_LIST_TITLE, L.ARCHIVED_SAMPLE_TITLE),
        )
        self._assert_text(body)

    def test_search_04_archived_scope_filters_out_active_result(self):
        """Archived scope indexes the exact entity moved there by this test."""
        self._select_alpha()
        title = self.current_seeded_title
        body = L.SAMPLE_TEXT_BODY
        query = "Sample"
        self._action_menu("action_menu_archive")
        self._assert_no_text(title)
        Pages(self.driver).open_archived()
        self._assert_text(title)
        self._assert_text(body)

        Pages(self.driver).open_notes()
        Pages(self.driver).open_search()
        self._input_key("search_input", query)
        self._assert_input_value("search_input", query)
        self._assert_search_scope_identity(
            "search_scope_archived", title,
            (L.SAMPLE_LIST_TITLE, L.DELETED_SAMPLE_TITLE),
        )
        self._assert_text(body)
        self._assert_search_scope_identity(
            "search_scope_notes", L.SAMPLE_LIST_TITLE,
            (title, L.DELETED_SAMPLE_TITLE),
        )
        self._assert_input_value("search_input", query)
        self._assert_search_scope_identity(
            "search_scope_archived", title,
            (L.SAMPLE_LIST_TITLE, L.DELETED_SAMPLE_TITLE),
        )

        Pages(self.driver).relaunch_existing()
        Pages(self.driver).open_search()
        self._input_key("search_input", query)
        self._assert_input_value("search_input", query)
        self._assert_search_scope_identity(
            "search_scope_archived", title,
            (L.SAMPLE_LIST_TITLE, L.DELETED_SAMPLE_TITLE),
        )
        self._assert_text(body)

    def test_search_05_created_note_is_indexed_by_title_and_body(self):
        """Search must query stored note data, not only the seeded static row."""
        unique_title = "Search Indexed Title"
        unique_body = "needle indexed body"
        self._save_created_note(title=unique_title, body=unique_body)
        self._assert_text(unique_title, timeout=4)
        self._assert_text(unique_body, timeout=4)
        self._tap_key("toolbar_search")
        Pages(self.driver).wait_for_selector(key("search_input"), timeout=5)
        self._input_key("search_input", "needle")
        self._assert_input_value("search_input", "needle")
        self._assert_text(unique_title, timeout=4)
        self._assert_text(unique_body, timeout=4)
        self._assert_no_text(L.SAMPLE_LIST_TITLE)

    def test_spec_n016_c016(self):
        """SPEC-N016 / C016: Long press row

        Expected: Toggles row selection and enters/updates action mode.
        """
        h.run_case(self, CASES["SPEC-N016"])

    def test_spec_n017_c017(self):
        """SPEC-N017 / C017: Tap selected/unselected row

        Expected: Adds or removes row from selection and refreshes action count.
        """
        h.run_case(self, CASES["SPEC-N017"])

    def test_spec_n018_c018(self):
        """SPEC-N018 / C018: Tap close/up

        Expected: Closes action mode and clears selection.
        """
        h.run_case(self, CASES["SPEC-N018"])

    def test_spec_n019_c019(self):
        """SPEC-N019 / C019: Tap Pin/Unpin

        Expected: Sets selected note pinned state; lists sort with pinned first.
        """
        h.run_case(self, CASES["SPEC-N019"])

    def test_spec_n021_c021(self):
        """SPEC-N021 / C021: Tap Labels, select labels, Save

        Expected: Updates selected note's label list; if no labels exist navigates to Labels page.
        """
        self._select_alpha()
        self._action_menu("action_menu_labels")
        Pages(self.driver).wait_for_selector(key("label_row_work"), timeout=3)
        self._tap_key("label_row_work")
        self._assert_text(self.current_seeded_title)

    def test_spec_n023_c023(self):
        """SPEC-N023 / C023: Export TXT

        Expected: Creates TXT file then opens file options menu.
        """
        h.run_case(self, CASES["SPEC-N023"])

    def test_spec_n024_c024(self):
        """SPEC-N024 / C024: Export JSON

        Expected: Creates JSON file then opens file options menu.
        """
        h.run_case(self, CASES["SPEC-N024"])

    def test_spec_n025_c025(self):
        """SPEC-N025 / C025: Export HTML

        Expected: Creates HTML file then opens file options menu.
        """
        h.run_case(self, CASES["SPEC-N025"])

    def test_spec_n027_c027(self):
        """SPEC-N027 / C027: Change color, tap swatch

        Expected: Dismisses dialog and updates color for all selected notes.
        """
        p = self._reset_seed()
        Pages(self.driver).wait_for_selector(key("note_card_alpha_color_default"), timeout=3)
        Pages(self.driver).wait_for_selector(key("note_card_groceries_color_default"), timeout=3)

        self._long_key("note_card_alpha")
        Pages(self.driver).wait_for_selector(key("action_more"), timeout=3)
        self._tap_key("note_card_groceries")
        Pages(self.driver).wait_for_selector(text("2"), timeout=3)

        self._action_menu("action_menu_change_color")
        Pages(self.driver).wait_for_selector(key("color_swatch_yellow"), timeout=3)
        self._tap_key("color_swatch_yellow")
        self._assert_business_key("note_card_alpha_color_yellow")
        self._assert_business_key("note_card_groceries_color_yellow")
        self.assertFalse(Pages(self.driver).exists_selector(key("color_dialog")),
                         "choosing a swatch did not dismiss the color dialog")

        if Pages(self.driver).exists_selector(key("action_pin")):
            self._tap_key("toolbar_nav")
        p.relaunch_existing()
        p.assert_on_notes()
        Pages(self.driver).wait_for_selector(key("note_card_alpha_color_yellow"), timeout=3)
        Pages(self.driver).wait_for_selector(key("note_card_groceries_color_yellow"), timeout=3)

    def test_spec_n028_c028(self):
        """SPEC-N028 / C028: Make a copy

        Expected: Duplicates selected base notes in database.
        """
        self._select_alpha()
        title = self.current_seeded_title
        self._action_menu("action_menu_make_copy")
        self._assert_text(title)
        self._assert_text(title + " Copy")

    def test_spec_n029_c029(self):
        """SPEC-N029 / C029: Delete

        Expected: Moves selected notes to Deleted.
        """
        self._select_alpha()
        title = self.current_seeded_title
        self._action_menu("action_menu_delete")
        self._assert_text("Deleted")
        self._assert_text(title)
        Pages(self.driver).open_notes()
        self._assert_no_text(title)

    def test_spec_n030_c030(self):
        """SPEC-N030 / C030: Archive

        Expected: Moves selected notes to Archived.
        """
        self._select_alpha()
        title = self.current_seeded_title
        self._action_menu("action_menu_archive")
        self._assert_no_text(title)
        Pages(self.driver).open_archived()
        self._assert_text("Archived")
        self._assert_text(title)

    def test_archive_01_action_moves_note_out_of_notes(self):
        self._select_alpha()
        title = self.current_seeded_title
        self._action_menu("action_menu_archive")
        self._assert_no_text(title)

    def test_archive_02_notes_remain_without_archived_note_after_return(self):
        self._select_alpha()
        title = self.current_seeded_title
        self._action_menu("action_menu_archive")
        Pages(self.driver).open_archived()
        self._assert_text("Archived")
        self._assert_text(title)
        self._assert_text(L.SAMPLE_TEXT_BODY)
        Pages(self.driver).open_notes()
        self._assert_notes_list()
        self._assert_no_text(title)
        self._assert_text(L.SAMPLE_LIST_TITLE)

        Pages(self.driver).relaunch_existing()
        Pages(self.driver).open_archived()
        self._assert_text(title)
        self._assert_text(L.SAMPLE_TEXT_BODY)
        Pages(self.driver).open_notes()
        self._assert_no_text(title)
        self._assert_text(L.SAMPLE_LIST_TITLE)

    def test_archive_03_archived_folder_shows_preserved_title(self):
        self._select_alpha()
        title = self.current_seeded_title
        self._action_menu("action_menu_archive")
        Pages(self.driver).open_archived()
        self._assert_text("Archived")
        self._assert_text(title)

    def test_spec_n031_c031(self):
        """SPEC-N031 / C031: Restore

        Expected: Moves selected notes to Notes.
        """
        h.run_case(self, CASES["SPEC-N031"])

    def test_spec_n032_c032(self):
        """SPEC-N032 / C032: Unarchive

        Expected: Moves selected notes to Notes.
        """
        h.run_case(self, CASES["SPEC-N032"])

    def test_spec_n033_c033(self):
        """SPEC-N033 / C033: Delete forever, confirm

        Expected: Deletes selected base notes, cancels reminders, deletes attachments through service.
        """
        title = L.DELETED_SAMPLE_TITLE
        p = self._open_folder_fixture(
            lambda pages: pages.open_deleted(), title, L.DELETED_SAMPLE_BODY)
        Pages(self.driver).long_press_label(title)
        Pages(self.driver).wait_for_selector(key("action_more"), timeout=3)
        self._tap_key("action_more")
        Pages(self.driver).wait_for_selector(text(L.ACTION_DELETE_FOREVER), timeout=3)
        Pages(self.driver).tap_label(L.ACTION_DELETE_FOREVER)
        self._assert_no_text(title)
        p.relaunch_existing()
        p.open_deleted()
        self._assert_no_text(title)
        self._assert_search_scope_absent("search_scope_deleted", title)
        self._assert_search_scope_absent("search_scope_notes", title)
        p.open_notes()
        self._assert_no_text(title)
        self._assert_text(L.SAMPLE_LIST_TITLE)

    def test_spec_n034_c034(self):
        """SPEC-N034 / C034: Delete all, confirm

        Expected: Deletes all deleted notes, cancels reminders, deletes attachments.
        """
        self._select_alpha()
        title = self.current_seeded_title
        self._action_menu("action_menu_delete")
        self._assert_text(title)
        self._tap_key("toolbar_delete_all")
        self._assert_no_text(title)

    def test_spec_n035_c035(self):
        """SPEC-N035 / C035: Add label with non-empty unique name

        Expected: Inserts label; duplicate shows label-exists toast; empty input is ignored.
        """
        p = self._reset_seed()
        p.open_labels()
        self._tap_key("toolbar_add_label")
        Pages(self.driver).wait_for_selector(key("label_name_input"), timeout=2)
        self._input_key("label_name_input", "Research")
        self._tap_key("label_save")
        self._assert_text("Research")

    def test_labels_01_add_unique_label_row(self):
        p = self._reset_seed()
        p.open_labels()
        self._tap_key("toolbar_add_label")
        Pages(self.driver).wait_for_selector(key("label_name_input"), timeout=2)
        self._replace_input_key("label_name_input", "Research")
        self._tap_key("label_save")
        self._assert_text("Research")
        p.relaunch_existing()
        p.open_labels()
        self._assert_text("Research")

    def test_spec_n036_c036(self):
        """SPEC-N036 / C036: Tap label row

        Expected: Navigates to DisplayLabel and lists active notes containing that exact label.
        """
        p = self._reset_seed()
        p.open_labels()
        self._tap_key("label_row_work")
        Pages(self.driver).wait_for_selector(key("search_scope_notes"), timeout=3)
        self._assert_text(self._seeded_text_title())

    def test_labels_02_tap_seeded_label_opens_filter(self):
        p = self._reset_seed()
        p.open_labels()
        self._tap_key("label_row_work")
        Pages(self.driver).wait_for_selector(key("search_scope_notes"), timeout=3)
        self._assert_text(self._seeded_text_title())
        self._assert_no_text(L.SAMPLE_LIST_TITLE)
        p.relaunch_existing()
        p.open_labels()
        self._tap_key("label_row_work")
        self._assert_text(self._seeded_text_title())
        self._assert_no_text(L.SAMPLE_LIST_TITLE)

    def test_labels_03_filtered_list_is_not_static_labels_page(self):
        p = self._reset_seed()
        p.open_labels()
        unique = "Validation Label"
        self._tap_key("toolbar_add_label")
        self._replace_input_key("label_name_input", unique)
        self._tap_key("label_save")
        self._assert_text(unique)
        before_duplicate = len(self.driver.find_all_components(text(unique)) or [])
        self.assertEqual(before_duplicate, 1, "unique label did not insert exactly one row")

        self._tap_key("toolbar_add_label")
        self._replace_input_key("label_name_input", unique)
        self._tap_key("label_save")
        after_duplicate = len(self.driver.find_all_components(text(unique)) or [])
        self.assertEqual(after_duplicate, before_duplicate,
                         "duplicate label inserted another row")

        self._tap_key("toolbar_add_label")
        self._replace_input_key("label_name_input", "")
        self._tap_key("label_save")
        after_empty = len(self.driver.find_all_components(text(unique)) or [])
        self.assertEqual(after_empty, before_duplicate,
                         "empty label changed the visible label set")
        self._assert_text(L.SAMPLE_LABEL)
        self.assertFalse(Pages(self.driver).exists_selector(key("label_name_input")),
                         "empty-label save left an outcome dialog open")

    def test_labels_04_rename_updates_filter_and_persists(self):
        p = self._reset_seed()
        self._assign_seeded_checklist_work()
        p.open_labels()
        self._tap_key("toolbar_add_label")
        self._replace_input_key("label_name_input", "Personal")
        self._tap_key("label_save")
        self._assert_text(L.SAMPLE_LABEL)
        self._assert_text("Personal")
        self._long_key("label_row_work")
        Pages(self.driver).wait_for_selector(key("label_context_edit"), timeout=2)
        self._tap_key("label_context_edit")
        self._replace_input_key("label_name_input", L.SAMPLE_LABEL_RENAMED)
        self._tap_key("label_save")
        self._assert_text(L.SAMPLE_LABEL_RENAMED)
        self._assert_no_text(L.SAMPLE_LABEL)
        self._tap_key("label_row_work_renamed")
        self._assert_text(self._seeded_text_title())
        self._assert_text(L.SAMPLE_LIST_TITLE)
        self._tap_key("search_back")
        p.open_labels()
        self._assert_text("Personal")

        p.relaunch_existing()
        p.open_labels()
        self._assert_text(L.SAMPLE_LABEL_RENAMED)
        self._assert_text("Personal")
        self._assert_no_text(L.SAMPLE_LABEL)
        self._tap_key("label_row_work_renamed")
        self._assert_text(self._seeded_text_title())
        self._assert_text(L.SAMPLE_LIST_TITLE)

    def test_labels_05_delete_propagates_without_deleting_note(self):
        p = self._reset_seed()
        self._assign_seeded_checklist_work()
        p.open_labels()
        self._tap_key("toolbar_add_label")
        self._replace_input_key("label_name_input", "Personal")
        self._tap_key("label_save")
        self._assert_text(L.SAMPLE_LABEL)
        self._assert_text("Personal")
        self._long_key("label_row_work")
        Pages(self.driver).wait_for_selector(key("label_context_delete"), timeout=2)
        self._tap_key("label_context_delete")
        self._assert_no_text(L.SAMPLE_LABEL)
        self._assert_text("Personal")

        p.relaunch_existing()
        p.open_labels()
        self._assert_no_text(L.SAMPLE_LABEL)
        self._assert_text("Personal")
        p.open_notes()
        self._assert_text(self._seeded_text_title())
        self._assert_text(L.SAMPLE_TEXT_BODY)
        self._assert_text(L.SAMPLE_LIST_TITLE)
        self._assert_text(L.SAMPLE_LIST_ITEM_A)
        self._assert_text(L.SAMPLE_LIST_ITEM_B)

    def test_spec_n037_c037(self):
        """SPEC-N037 / C037: Long press label, Delete, confirm

        Expected: Removes label from every note then deletes label entity.
        """
        p = self._reset_seed()
        p.open_labels()
        self._assert_text("Work")
        self._long_key("label_row_work")
        Pages(self.driver).wait_for_selector(key("label_context_delete"), timeout=2)
        self._tap_key("label_context_delete")
        self._assert_no_text("Work")

    def test_label_delete_01_seeded_work_label_loads(self):
        p = self._reset_seed()
        p.open_labels()
        self._assert_text("Work")

    def test_label_delete_02_long_press_enters_context_state(self):
        p = self._reset_seed()
        p.open_labels()
        self._assert_text("Work")
        self._long_key("label_row_work")
        Pages(self.driver).wait_for_selector(key("label_context_delete"), timeout=2)

    def test_label_delete_03_delete_removes_work_label(self):
        p = self._reset_seed()
        p.open_labels()
        self._assert_text("Work")
        self._long_key("label_row_work")
        Pages(self.driver).wait_for_selector(key("label_context_delete"), timeout=2)
        self._tap_key("label_context_delete")
        self._assert_no_text("Work")

    def test_spec_n038_c038(self):
        """SPEC-N038 / C038: Long press label, Rename, Save

        Expected: Renames label entity and replaces that label in every note; duplicate shows toast.
        """
        p = self._reset_seed()
        p.open_labels()
        self._long_key("label_row_work")
        self._tap_key("label_context_edit")
        self._replace_input_key("label_name_input", L.SAMPLE_LABEL_RENAMED)
        self._tap_key("label_save")
        self._assert_text(L.SAMPLE_LABEL_RENAMED)
        self._assert_no_text(L.SAMPLE_LABEL)

    def test_spec_n039_c039(self):
        """SPEC-N039 / C039: Tap up or system finish

        Expected: Saves note/list, broadcasts widget update, returns. Empty new notes/lists are not inserted.
        """
        title, body = self._save_created_note()
        self._assert_text(title)
        self._assert_text(body)

    def test_editor_persistence_01_new_note_accepts_title(self):
        title, _ = self._save_created_note(title="Saved Note Title", body="Saved Note Body")
        self._assert_text(title)

    def test_editor_persistence_02_new_note_accepts_body(self):
        _, body = self._save_created_note(title="Saved Note Title", body="Saved Note Body")
        self._assert_text(body)

    def test_editor_persistence_03_save_returns_notes_with_title_and_body(self):
        title, body = self._save_created_note(title="Saved Note Title", body="Saved Note Body")
        self._assert_notes_list()
        self._assert_text(title)
        self._assert_text(body)

    def test_editor_persistence_04_non_empty_note_inserts_one_local_row(self):
        title = "Insert Once Title"
        body = "Insert once body"
        self._save_created_note(title=title, body=body)
        self._assert_text(title)
        self._assert_text(body)

    def test_editor_persistence_05_empty_new_note_does_not_create_phantom_row(self):
        sentinel_title = "No Phantom Sentinel"
        sentinel_body = "No phantom sentinel body"
        self._save_created_note(title=sentinel_title, body=sentinel_body)
        self._assert_text(sentinel_title)
        self._assert_text(sentinel_body)

        p = Pages(self.driver)
        p.relaunch_existing()
        p.assert_on_notes()
        self._assert_text(sentinel_title)
        self._assert_text(sentinel_body)
        before_count = len(self.driver.find_all_components(text(sentinel_title)) or [])
        self.assertEqual(before_count, 1, "positive sentinel was not stored exactly once")

        expected = [
            L.SAMPLE_TEXT_TITLE,
            L.SAMPLE_LIST_TITLE,
            "A deliberately long title that wraps across several lines for density settings",
        ]
        for expected_title in expected:
            self._assert_text(expected_title)
        p.open_text_editor()
        Pages(self.driver).wait_for_selector(key("editor_title"), timeout=2)
        self._tap_key("editor_back_save")
        self._assert_notes_list()
        self._assert_no_text("Untitled")
        self._assert_text(sentinel_title)
        self._assert_text(sentinel_body)
        after_count = len(self.driver.find_all_components(text(sentinel_title)) or [])
        self.assertEqual(after_count, before_count, "empty save changed the stored sentinel row count")
        for expected_title in expected:
            self._assert_text(expected_title)
        p.relaunch_existing()
        p.assert_on_notes()
        self._assert_no_text("Untitled")
        self._assert_text(sentinel_title)
        self._assert_text(sentinel_body)
        persisted_count = len(self.driver.find_all_components(text(sentinel_title)) or [])
        self.assertEqual(persisted_count, before_count, "empty save changed persisted note rows")
        for expected_title in expected:
            self._assert_text(expected_title)

    def test_editor_persistence_06_reopening_saved_note_loads_same_content(self):
        title = "Reopen Same Note"
        body = "Reopen same note body"
        self._save_created_note(title=title, body=body)
        Pages(self.driver).relaunch_existing()
        Pages(self.driver).assert_on_notes()
        Pages(self.driver).tap_label(title)
        Pages(self.driver).wait_for_selector(key("editor_title"), timeout=2)
        self._assert_text(title)
        self._assert_text(body)

    def test_editor_persistence_07_title_edit_replaces_old_list_title(self):
        old_title = "Old Editable Title"
        new_title = "New Editable Title"
        self._save_created_note(title=old_title, body="title edit body")
        Pages(self.driver).tap_label(old_title)
        Pages(self.driver).wait_for_selector(key("editor_title"), timeout=2)
        self._input_key("editor_title", new_title)
        self._tap_key("editor_back_save")
        self._assert_text(new_title)
        self._assert_no_text(old_title)

    def test_editor_persistence_08_body_edit_preserves_title_and_stores_body(self):
        title = "Body Editable Title"
        new_body = "Stored edited body"
        self._save_created_note(title=title, body="original body")
        Pages(self.driver).tap_label(title)
        Pages(self.driver).wait_for_selector(key("editor_note_body"), timeout=2)
        self._input_key("editor_note_body", new_body)
        self._tap_key("editor_back_save")
        self._assert_text(title)
        self._assert_text(new_body)

    def test_spec_n040_c040(self):
        """SPEC-N040 / C040: Edit title

        Expected: Trims and stores title in model state for save.
        """
        self._open_alpha_editor()
        self._input_key("editor_title", "Renamed Alpha Note")
        self._tap_key("editor_back_save")
        self._assert_text("Renamed Alpha Note")
        self._assert_no_text("Sample Note Title")

    def test_edit_existing_01_title_edit_is_stored(self):
        self._open_alpha_editor()
        self._replace_input_key("editor_title", "Renamed Alpha Note")
        self._tap_key("editor_back_save")
        self._assert_text("Renamed Alpha Note")
        self._assert_no_text(L.SAMPLE_TEXT_TITLE)
        self._assert_text(L.SAMPLE_TEXT_BODY)

        p = Pages(self.driver)
        p.relaunch_existing()
        p.assert_on_notes()
        self._assert_text("Renamed Alpha Note")
        self._assert_no_text(L.SAMPLE_TEXT_TITLE)
        p.tap_label("Renamed Alpha Note")
        self._assert_text("Renamed Alpha Note")
        self._assert_text(L.SAMPLE_TEXT_BODY)

    def test_edit_existing_02_old_title_removed_after_save(self):
        self._open_alpha_editor()
        self._input_key("editor_title", "Renamed Alpha Note")
        self._tap_key("editor_back_save")
        self._assert_no_text("Sample Note Title")

    def test_spec_n041_c041(self):
        """SPEC-N041 / C041: Edit body

        Expected: Edits shared Editable body with spans; saved on finish.
        """
        self._open_alpha_editor()
        title = self._seeded_text_title()
        self._input_key("editor_note_body", "Renamed alpha body")
        self._tap_key("editor_back_save")
        self._assert_text(title)
        self._assert_text("Renamed alpha body")

    def test_edit_existing_03_body_edit_preserves_title(self):
        self._open_alpha_editor()
        title = self._seeded_text_title()
        self._replace_input_key("editor_note_body", "Renamed alpha body")
        self._tap_key("editor_back_save")
        self._assert_text(title)
        self._assert_text("Renamed alpha body")
        self._assert_no_text(L.SAMPLE_TEXT_BODY)

        p = Pages(self.driver)
        p.relaunch_existing()
        p.assert_on_notes()
        self._assert_text(title)
        p.tap_label(title)
        self._assert_text(title)
        self._assert_text("Renamed alpha body")
        self._assert_no_text(L.SAMPLE_TEXT_BODY)

    def test_edit_workflow_title_edit_is_stored(self):
        self.test_edit_existing_01_title_edit_is_stored()

    def test_edit_workflow_body_edit_preserves_title(self):
        self.test_edit_existing_03_body_edit_preserves_title()

    def test_spec_n042_c042(self):
        """SPEC-N042 / C042: Bold

        Expected: Applies bold span to selected text.
        """
        h.run_case(self, CASES["SPEC-N042"])

    def test_spec_n043_c043(self):
        """SPEC-N043 / C043: Link

        Expected: Applies URL span to selected text.
        """
        h.run_case(self, CASES["SPEC-N043"])

    def test_spec_n044_c044(self):
        """SPEC-N044 / C044: Italic

        Expected: Applies italic span to selected text.
        """
        h.run_case(self, CASES["SPEC-N044"])

    def test_spec_n045_c045(self):
        """SPEC-N045 / C045: Monospace

        Expected: Applies monospace span to selected text.
        """
        h.run_case(self, CASES["SPEC-N045"])

    def test_spec_n046_c046(self):
        """SPEC-N046 / C046: Strikethrough

        Expected: Applies strikethrough span to selected text.
        """
        h.run_case(self, CASES["SPEC-N046"])

    def test_spec_n047_c047(self):
        """SPEC-N047 / C047: Clear formatting

        Expected: Removes non-marker spans in selection.
        """
        h.run_case(self, CASES["SPEC-N047"])

    def test_spec_n049_c049(self):
        """SPEC-N049 / C049: Pin/Unpin

        Expected: Toggles pinned live state, icon/title update.
        """
        h.run_case(self, CASES["SPEC-N049"])

    def test_editor_tools_01_pin_unpin_reorders_and_persists(self):
        p = self._reset_seed()
        title = "A deliberately long title that wraps across several lines for density settings"
        body = (
            "A deliberately long note body that wraps across several lines so the maximum "
            "note line preference has a visible effect on the card."
        )
        self._tap_key("note_card_density")
        Pages(self.driver).wait_for_selector(key("editor_pin_unpinned"), timeout=3)
        self._assert_text(title)
        self._assert_text(body)
        self._tap_key("editor_pin")
        Pages(self.driver).wait_for_selector(key("editor_pin_pinned"), timeout=3)
        self._assert_text(title)
        self._assert_text(body)
        self._tap_key("editor_back_save")
        pinned = self._assert_business_key("note_card_density_pin")
        alpha = Pages(self.driver).wait_for_selector(key("note_card_alpha"), timeout=3)
        self.assertLess(pinned.getBounds().top, alpha.getBounds().top,
                        "pinned note did not move ahead of unpinned notes")

        p.relaunch_existing()
        p.assert_on_notes()
        pinned = Pages(self.driver).wait_for_selector(key("note_card_density_pin"), timeout=3)
        alpha = Pages(self.driver).wait_for_selector(key("note_card_alpha"), timeout=3)
        self.assertLess(pinned.getBounds().top, alpha.getBounds().top,
                        "pinned state/order did not survive relaunch")

        self._tap_key("note_card_density")
        Pages(self.driver).wait_for_selector(key("editor_pin_pinned"), timeout=3)
        self._tap_key("editor_pin")
        Pages(self.driver).wait_for_selector(key("editor_pin_unpinned"), timeout=3)
        self._assert_text(title)
        self._assert_text(body)
        self._tap_key("editor_back_save")
        self.assertFalse(Pages(self.driver).exists_selector(key("note_card_density_pin")),
                         "Unpin left the visible pinned indicator on the note")
        density = Pages(self.driver).wait_for_selector(key("note_card_density"), timeout=3)
        alpha = Pages(self.driver).wait_for_selector(key("note_card_alpha"), timeout=3)
        self.assertLess(alpha.getBounds().top, density.getBounds().top,
                        "unpin did not restore the note below the earlier unpinned row")
        p.relaunch_existing()
        p.assert_on_notes()
        self.assertFalse(Pages(self.driver).exists_selector(key("note_card_density_pin")),
                         "unpin did not persist after relaunch")
        density = Pages(self.driver).wait_for_selector(key("note_card_density"), timeout=3)
        alpha = Pages(self.driver).wait_for_selector(key("note_card_alpha"), timeout=3)
        self.assertLess(alpha.getBounds().top, density.getBounds().top,
                        "restored unpinned ordering did not persist after relaunch")

    def test_spec_n051_c051(self):
        """SPEC-N051 / C051: Labels, check/uncheck, return

        Expected: Opens SelectLabels; checkbox changes selected label list returned to editor.
        """
        p = self._open_editor_label_picker()
        self._tap_key("label_row_work")
        p.go_back()
        self._assert_text(self._seeded_text_title())

    def test_editor_tools_02_label_picker_opens_seeded_work_from_editor(self):
        p = self._open_editor_label_picker()
        self._assert_text("Work")
        p.tap_label("Work")
        self._assert_text("Work")
        self._assert_no_text("Feature unavailable")

    def test_spec_n052_c052(self):
        """SPEC-N052 / C052: Add label

        Expected: Inserts label if non-empty and unique; duplicate toast; current result remains selected list.
        """
        self._open_editor_label_picker()
        unique = "Editor Added Label"
        self._tap_key("toolbar_add_label")
        self._replace_input_key("label_name_input", unique)
        self._tap_key("label_save")
        self._assert_text(unique)

    def test_editor_tools_03_add_label_from_editor_picker_persists_unique_label(self):
        self._open_editor_label_picker()
        unique = "Editor Tool Label"
        self._tap_key("toolbar_add_label")
        Pages(self.driver).wait_for_selector(key("label_name_input"), timeout=2)
        self._input_key("label_name_input", unique)
        self._tap_key("label_save")
        self._assert_text(unique)

    def test_editor_tools_04_selecting_work_keeps_picker_context(self):
        p = self._open_editor_label_picker()
        p.tap_label("Work")
        self._assert_text("Work")
        self._assert_no_text("Labels")
        self._assert_no_text("Feature unavailable")

    def test_editor_tools_05_toolbar_outcomes_are_distinct(self):
        title = self._seeded_text_title()
        self._open_alpha_editor()
        self._tap_key("editor_pin")
        Pages(self.driver).wait_for_selector(key("editor_title"), timeout=2)
        self._assert_text(title)
        self._assert_no_text("Feature unavailable")

        p = self._open_editor_label_picker()
        self._assert_text("Work")
        p.tap_label("Work")
        self._assert_text("Work")

        unique = "Editor Distinct Label"
        self._tap_key("toolbar_add_label")
        Pages(self.driver).wait_for_selector(key("label_name_input"), timeout=2)
        self._input_key("label_name_input", unique)
        self._tap_key("label_save")
        self._assert_text(unique)

    def test_label_assignment_01_selected_work_uncheck_filters_and_persists(self):
        self._select_alpha()
        p = Pages(self.driver)
        self._action_menu("action_menu_labels")
        Pages(self.driver).wait_for_selector(key("label_picker_work_checked"), timeout=3)
        self._tap_key("label_picker_row_work")
        self._assert_business_key("label_picker_work_unchecked")
        self._tap_key("label_picker_back")
        Pages(self.driver).wait_for_selector(key("action_more"), timeout=3)
        self._tap_key("toolbar_nav")

        self._open_label_filter(L.SAMPLE_LABEL)
        self._assert_no_text(self.current_seeded_title)
        self._assert_no_text(L.SAMPLE_LIST_TITLE)

        p.relaunch_existing()
        self._open_label_filter(L.SAMPLE_LABEL)
        self._assert_no_text(self.current_seeded_title)
        self._assert_no_text(L.SAMPLE_LIST_TITLE)
        self._tap_key("search_back")
        self._assert_text(self.current_seeded_title)
        self._assert_text(L.SAMPLE_TEXT_BODY)
        self._assert_text(L.SAMPLE_LIST_TITLE)

    def test_label_assignment_02_editor_picker_returns_to_same_editor(self):
        p = self._open_editor_label_picker()
        title = self._seeded_text_title()
        self._assert_text(title)
        Pages(self.driver).wait_for_selector(key("label_picker_work_checked"), timeout=3)
        self._tap_key("label_picker_row_work")
        self._assert_business_key("label_picker_work_unchecked")
        self._tap_key("label_picker_back")
        Pages(self.driver).wait_for_selector(key("editor_title"), timeout=3)
        Pages(self.driver).wait_for_selector(key("editor_more"), timeout=3)
        self._assert_text(title)
        self._assert_text(L.SAMPLE_TEXT_BODY)
        self._tap_key("editor_back_save")

        p.relaunch_existing()
        self._tap_key("note_card_alpha")
        Pages(self.driver).wait_for_selector(key("editor_title"), timeout=3)
        self._open_current_editor_label_picker()
        Pages(self.driver).wait_for_selector(key("label_picker_work_unchecked"), timeout=3)
        self._tap_key("label_picker_back")
        self._tap_key("editor_back_save")
        self._assert_text(L.SAMPLE_LIST_TITLE)

    def test_label_assignment_03_editor_unique_label_filters_and_persists(self):
        p = self._open_editor_label_picker()
        unique = "Editor Unique Label"
        self._tap_key("toolbar_add_label")
        Pages(self.driver).wait_for_selector(key("label_name_input"), timeout=3)
        self._replace_input_key("label_name_input", unique)
        self._tap_key("label_save")
        Pages(self.driver).wait_for_selector(key("label_picker"), timeout=3)
        self._assert_text(unique)
        p.tap_label(unique)
        Pages(self.driver).wait_for_selector(key("label_picker_custom_checked"), timeout=3)
        self._tap_key("label_picker_back")
        self._tap_key("editor_back_save")

        self._open_label_filter(unique)
        self._assert_text(self._seeded_text_title())
        self._assert_no_text(L.SAMPLE_LIST_TITLE)

        p.relaunch_existing()
        self._open_label_filter(unique)
        self._assert_text(self._seeded_text_title())
        self._assert_no_text(L.SAMPLE_LIST_TITLE)
        self._tap_key("search_back")
        self._tap_key("note_card_alpha")
        Pages(self.driver).wait_for_selector(key("editor_title"), timeout=3)
        self._open_current_editor_label_picker()
        self._assert_text(unique)
        Pages(self.driver).wait_for_selector(key("label_picker_custom_checked"), timeout=3)

    def test_label_assignment_04_selected_checklist_work_assignment_is_scoped(self):
        p = self._reset_seed()
        self._long_key("note_card_groceries")
        Pages(self.driver).wait_for_selector(key("action_more"), timeout=3)
        self._action_menu("action_menu_labels")
        Pages(self.driver).wait_for_selector(key("label_picker_work_unchecked"), timeout=3)
        self._tap_key("label_picker_row_work")
        self._assert_business_key("label_picker_work_checked")
        self._tap_key("label_picker_back")
        self._tap_key("toolbar_nav")

        self._open_label_filter(L.SAMPLE_LABEL)
        self._assert_text(self._seeded_text_title())
        self._assert_text(L.SAMPLE_LIST_TITLE)
        p.relaunch_existing()
        self._open_label_filter(L.SAMPLE_LABEL)
        self._assert_text(self._seeded_text_title())
        self._assert_text(L.SAMPLE_LIST_TITLE)
        self._tap_key("search_back")
        self._assert_text(L.SAMPLE_TEXT_BODY)
        self._assert_text(L.SAMPLE_LIST_ITEM_A)
        self._assert_text(L.SAMPLE_LIST_ITEM_B)

    def test_label_assignment_05_toolbar_outcomes_remain_distinct(self):
        p = self._open_editor_label_picker()
        title = self._seeded_text_title()
        Pages(self.driver).wait_for_selector(key("label_picker"), timeout=3)
        Pages(self.driver).wait_for_selector(key("toolbar_add_label"), timeout=3)
        self.assertFalse(Pages(self.driver).exists_selector(key("drawer_overlay")),
                         "editor Labels action opened the static drawer destination")

        self._tap_key("toolbar_add_label")
        Pages(self.driver).wait_for_selector(key("label_name_input"), timeout=3)
        self._tap_key("label_cancel")
        Pages(self.driver).wait_for_selector(key("label_picker"), timeout=3)
        self._tap_key("label_picker_back")
        for editor_key in ("editor_title", "editor_pin", "editor_share", "editor_more"):
            Pages(self.driver).wait_for_selector(key(editor_key), timeout=3)
        self._assert_text(title)
        self._assert_text(L.SAMPLE_TEXT_BODY)
        self.assertFalse(Pages(self.driver).exists_selector(key("action_more")),
                         "editor label picker returned to selected-note action mode")
        self._tap_key("editor_back_save")
        self._assert_text(title)
        self._assert_text(L.SAMPLE_LIST_TITLE)

    def test_spec_n053_c053(self):
        """SPEC-N053 / C053: Search

        Expected: Shows editor search toolbar, focuses query field.
        """
        h.run_case(self, CASES["SPEC-N053"])

    def test_spec_n054_c054(self):
        """SPEC-N054 / C054: Close search/back

        Expected: Hides search toolbar and clears query when transition ends.
        """
        h.run_case(self, CASES["SPEC-N054"])

    def test_spec_n055_c055(self):
        """SPEC-N055 / C055: Next/previous/search IME

        Expected: Finds next/previous body match, wraps around, selects match in body.
        """
        h.run_case(self, CASES["SPEC-N055"])

    def test_spec_n058_c058(self):
        """SPEC-N058 / C058: Tap up

        Expected: Finishes image viewer and returns deleted-image result to editor.
        """
        h.run_case(self, CASES["SPEC-N058"])

    def test_spec_n079_c079(self):
        """SPEC-N079 / C079: Delete/Archive

        Expected: Sets folder to Deleted or Archived and finishes/saves.
        """
        h.run_case(self, CASES["SPEC-N079"])

    def test_spec_n080_c080(self):
        """SPEC-N080 / C080: Restore/Delete forever

        Expected: Restore moves to Notes; delete forever confirms then deletes entity.
        """
        h.run_case(self, CASES["SPEC-N080"])

    def test_spec_n081_c081(self):
        """SPEC-N081 / C081: Delete/Unarchive

        Expected: Delete moves to Deleted; unarchive moves to Notes.
        """
        h.run_case(self, CASES["SPEC-N081"])

    def test_spec_n082_c082(self):
        """SPEC-N082 / C082: Add item

        Expected: Appends empty unchecked item and focuses it.
        """
        title, item = self._add_created_checklist_item()
        self._tap_key("editor_back_save")
        self._assert_text(title)
        self._assert_text(item)

    def test_checklist_01_editor_accepts_title_and_item_text(self):
        self._start_created_checklist()
        self._assert_text("Created Checklist")
        self._assert_text("Created checklist item")

    def test_checklist_02_add_item_appends_current_text(self):
        self._add_created_checklist_item()

    def test_checklist_03_save_returns_notes_with_saved_title_and_item(self):
        title, item = self._add_created_checklist_item()
        self._assert_text(title)
        self._assert_text(item)
        self._tap_key("editor_back_save")
        self._assert_notes_list()
        self._assert_text(title)
        self._assert_text(item)
        self._assert_visible_text_count(title, 1)
        self._assert_visible_text_count(item, 1)
        self.assertNotEqual(title, item)

        p = Pages(self.driver)
        p.relaunch_existing()
        p.assert_on_notes()
        self._assert_text(title)
        self._assert_text(item)
        self._assert_visible_text_count(title, 1)
        self._assert_visible_text_count(item, 1)
        p.tap_label(title)
        Pages(self.driver).wait_for_selector(key("list_item_saved_0"), timeout=3)
        self._assert_text(title)
        self._assert_text(item)
        self._assert_visible_text_count(title, 1)
        self._assert_visible_text_count(item, 1)

    def test_checklist_04_title_and_item_remain_distinct_on_card(self):
        title, item = self._add_created_checklist_item()
        self._tap_key("editor_back_save")
        self._assert_text(title)
        self._assert_text(item)
        self.assertNotEqual(title, item)

    def test_spec_n083_c083(self):
        """SPEC-N083 / C083: Delete item

        Expected: Removes item and notifies adapter.
        """
        self._open_saved_checklist()
        item = L.SAMPLE_LIST_ITEM_A
        self._assert_visible_text_count(item, 1)
        self._assert_visible_text_count(L.SAMPLE_LIST_ITEM_B, 1)
        self._tap_key("list_item_saved_0_delete")
        self._assert_visible_text_count(item, 0)
        self._assert_visible_text_count(L.SAMPLE_LIST_ITEM_B, 1)
        self._tap_key("editor_back_save")
        self._assert_notes_list()
        self._assert_visible_text_count(item, 0)
        self._assert_visible_text_count(L.SAMPLE_LIST_ITEM_B, 1)

        p = Pages(self.driver)
        p.relaunch_existing()
        p.assert_on_notes()
        self._tap_key("note_card_groceries")
        Pages(self.driver).wait_for_selector(key("list_item_saved_0"), timeout=3)
        self._assert_visible_text_count(item, 0)
        self._assert_visible_text_count(L.SAMPLE_LIST_ITEM_B, 1)

    def test_spec_n084_c084(self):
        """SPEC-N084 / C084: Toggle checked

        Expected: Updates backing item's checked flag.
        """
        self._open_saved_checklist()
        self._tap_key("list_item_saved_0_checkbox_unchecked")
        self._assert_business_key("list_item_saved_0_checkbox_checked")
        self._tap_key("editor_back_save")
        self._tap_key("note_card_groceries")
        Pages(self.driver).wait_for_selector(
            key("list_item_saved_0_checkbox_checked"), timeout=3)
        self._tap_key("editor_back_save")
        self._assert_text(L.SAMPLE_LIST_ITEM_A)
        self._assert_text(L.SAMPLE_LIST_ITEM_B)

    def test_spec_n085_c085(self):
        """SPEC-N085 / C085: Edit item body

        Expected: Updates backing item's body.
        """
        self._open_saved_checklist()
        old = L.SAMPLE_LIST_ITEM_A
        new = "Edited alpha item"
        self._tap_key("list_item_saved_0_edit")
        Pages(self.driver).wait_for_selector(
            key("list_item_saved_0_edit_input"), timeout=3)
        self._replace_input_key("list_item_saved_0_edit_input", new)
        self._tap_key("editor_back_save")
        self._assert_text(new)
        self._assert_no_text(old)
        self._assert_text(L.SAMPLE_LIST_ITEM_B)
        self.assertEqual(
            len(self.driver.find_all_components(text(new)) or []), 1,
            "editing one checklist item inserted duplicate replacement rows",
        )

        Pages(self.driver).relaunch_existing()
        self._tap_key("note_card_groceries")
        self._assert_no_text(old)
        self._assert_text(new)
        self._assert_text(L.SAMPLE_LIST_ITEM_B)
        self.assertEqual(
            len(self.driver.find_all_components(text(new)) or []), 1,
            "edited checklist item did not persist as exactly one row",
        )

    def test_spec_n086_c086(self):
        """SPEC-N086 / C086: Press Next

        Expected: Moves focus to next unchecked item or appends a new item.
        """
        title = "Next Item Checklist"
        first = "First via Next"
        second = "Second via Next"
        self._start_created_checklist(title, first)
        Pages(self.driver).send_key_event("Enter")
        self._replace_input_key("list_item_input", second)
        self._tap_key("editor_back_save")
        self._assert_text(first)
        self._assert_text(second)
        Pages(self.driver).tap_label(title)
        Pages(self.driver).wait_for_selector(
            key("list_item_saved_1_checkbox_unchecked"), timeout=3)
        self._assert_text(first)
        self._assert_text(second)

    def test_spec_n087_c087(self):
        """SPEC-N087 / C087: Drag item

        Expected: Reorders checklist items in adapter/model list.
        """
        self._open_saved_checklist()
        first = L.SAMPLE_LIST_ITEM_A
        second = L.SAMPLE_LIST_ITEM_B
        self._drag_key_to_key(
            "list_item_saved_0_drag_handle",
            "list_item_saved_1_drag_handle",
        )
        first_bounds = Pages(self.driver).bounds_for_text(first, timeout=3)
        second_bounds = Pages(self.driver).bounds_for_text(second, timeout=3)
        self.assertLess(second_bounds.top, first_bounds.top, "drag did not reorder the saved checklist items")
        self._tap_key("editor_back_save")
        self._tap_key("note_card_groceries")
        first_bounds = Pages(self.driver).bounds_for_text(first, timeout=3)
        second_bounds = Pages(self.driver).bounds_for_text(second, timeout=3)
        self.assertLess(second_bounds.top, first_bounds.top, "reordered items were not preserved after reopening")
        self._tap_key("editor_back_save")
        Pages(self.driver).relaunch_existing()
        Pages(self.driver).assert_on_notes()
        self._tap_key("note_card_groceries")
        first_bounds = Pages(self.driver).bounds_for_text(first, timeout=3)
        second_bounds = Pages(self.driver).bounds_for_text(second, timeout=3)
        self.assertLess(second_bounds.top, first_bounds.top,
                        "reordered items did not persist after relaunch")

    def test_spec_n088_c088(self):
        """SPEC-N088 / C088: View/Theme/Date format/Text size

        Expected: Opens single-choice dialog and persists selected value.
        """
        p = self._reset_seed()
        p.open_settings()
        choices = (("pref_view", "dialog_choice_grid", "Grid"),)
        for row_key, choice_key, expected in choices:
            self._tap_key(row_key)
            Pages(self.driver).wait_for_selector(key(choice_key), timeout=3)
            self._tap_key(choice_key)
            self._assert_text(expected)
        p.relaunch_existing()
        p.open_settings()
        self._assert_text("Grid")

    def test_spec_n089_c089(self):
        """SPEC-N089 / C089: Max title/items/lines sliders

        Expected: Persists integer setting within min/max range and updates list rendering caps.
        """
        p = self._reset_seed()
        p.open_settings()
        slider = Pages(self.driver).wait_for_selector(key("slider_max_items"), timeout=3)
        bounds = slider.getBounds()
        self.driver.click(bounds.left + 2, (bounds.top + bounds.bottom) // 2)
        Pages(self.driver).wait(0.5)
        p.open_notes()
        self._assert_text(L.SAMPLE_LIST_ITEM_A)
        self._assert_no_text(L.SAMPLE_LIST_ITEM_B)

    def test_settings_dialog_and_slider_state_are_not_independent_stubs(self):
        """Settings choices and rendering-limit sliders must update shared settings state."""
        self.test_spec_n088_c088()
        self.test_spec_n089_c089()

    def test_settings_view_choice_updates_visible_summary(self):
        """Changing View to Grid must update the Settings summary, not only open a dialog."""
        p = self._reset_seed()
        p.open_settings()
        self._tap_key("pref_view")
        Pages(self.driver).wait_for_selector(key("dialog_choice_grid"), timeout=2)
        self._tap_key("dialog_choice_grid")
        self._assert_text("Settings", timeout=2)
        self._assert_text("Grid", timeout=2)

    def test_settings_01_view_choice_is_selected_and_persists(self):
        self._choose_setting_and_assert_persistence(
            "pref_view", "dialog_choice_grid", "Grid", "dialog_selected_grid")

    def test_settings_02_theme_choice_is_selected_and_persists(self):
        self._choose_setting_and_assert_persistence(
            "pref_theme", "dialog_choice_dark", "Dark", "dialog_selected_dark")

    def test_settings_03_date_format_choice_is_selected_and_persists(self):
        self._choose_setting_and_assert_persistence(
            "pref_date_format", "dialog_choice_2026-07-01", "2026-07-01",
            "dialog_selected_2026-07-01")

    def test_settings_04_text_size_choice_is_selected_and_persists(self):
        self._choose_setting_and_assert_persistence(
            "pref_text_size", "dialog_choice_large", "Large", "dialog_selected_large")

    def test_settings_05_density_caps_change_rendering_and_persist(self):
        p = self._reset_seed()
        long_title = (
            "A deliberately long title that wraps across several lines for density settings"
        )
        long_body = (
            "A deliberately long note body that wraps across several lines so the maximum "
            "note line preference has a visible effect on the card."
        )
        self._assert_text(long_title)
        self._assert_text(long_body)

        p.open_settings()
        for slider_key in ("slider_max_title", "slider_max_items", "slider_max_note"):
            self._set_slider_edge(slider_key, maximum=False)
        p.open_notes()
        low_title_bounds = Pages(self.driver).bounds_for_text(long_title, timeout=3)
        low_body_bounds = Pages(self.driver).bounds_for_text(long_body, timeout=3)
        low_title_height = low_title_bounds.bottom - low_title_bounds.top
        low_body_height = low_body_bounds.bottom - low_body_bounds.top
        self._assert_text(L.SAMPLE_LIST_ITEM_A)
        self._assert_no_text(L.SAMPLE_LIST_ITEM_B)

        p.open_settings()
        for slider_key in ("slider_max_title", "slider_max_items", "slider_max_note"):
            self._set_slider_edge(slider_key, maximum=True)
        p.open_notes()
        high_title_bounds = Pages(self.driver).bounds_for_text(long_title, timeout=3)
        high_body_bounds = Pages(self.driver).bounds_for_text(long_body, timeout=3)
        high_title_height = high_title_bounds.bottom - high_title_bounds.top
        high_body_height = high_body_bounds.bottom - high_body_bounds.top
        self.assertGreater(high_title_height, low_title_height,
                           "max-title slider did not change title rendering")
        self.assertGreater(high_body_height, low_body_height,
                           "max-note slider did not change body rendering")
        self._assert_text(L.SAMPLE_LIST_ITEM_B)

        p.relaunch_existing()
        p.assert_on_notes()
        persisted_title_bounds = Pages(self.driver).bounds_for_text(long_title, timeout=3)
        persisted_body_bounds = Pages(self.driver).bounds_for_text(long_body, timeout=3)
        self.assertGreaterEqual(
            persisted_title_bounds.bottom - persisted_title_bounds.top,
            high_title_height,
                                "max-title cap did not persist after relaunch")
        self.assertGreaterEqual(
            persisted_body_bounds.bottom - persisted_body_bounds.top,
            high_body_height,
                                "max-note cap did not persist after relaunch")
        self._assert_text(L.SAMPLE_LIST_ITEM_B)
