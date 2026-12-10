# Phase 1 Spec And Test-Case Contract

Phase 1 turns source-grounded requirements into atomic acceptance clauses and
human-readable test cases. It is device-free. It does not write business
Hypium, guess live Harmony selectors, or claim business coverage.

## Required Outputs

- `<business_spec_dir>/*-SPEC.md` and private `.trace/*.md`
- `business_spec.jsonl` and `functional_business_spec.jsonl`
- `data_fixture_manifest.json`
- `control_test_gate.json`, `clause_coverage.json`, and `spec_index.json`
- `<business_spec_dir>/test_case.md` and `pre_test_case.md`
- a small testcase input such as `testcases.json` when the HomeTrans testcase
  tooling is available
- `<ui_spec_dir>/spec.jsonl` and `summary.json`
- optional UI-smoke harness/tests, separately accounted from business clauses
- Phase 1 `a2h-test-reviewer` report and checkpoint

Do not require `gui_scenarios.jsonl`, a trajectory schema, replay bindings, or a
business `spec*_test.py` in Phase 1. Existing legacy files may remain for old
runs, but they are not canonical inputs for new runs.

## Atomic Clause Rules

Read `<requirements_dir>/hmos_requirement.md` directly. Every source-derived
user-invokable control has one or more atomic clauses or a source-backed
platform/manual/excluded/blocked classification.

An atomic `clause_id` represents one outcome that can independently pass or
fail. Split one workflow when it contains separately observable results. Each
clause records:

- `spec_id`, `clause_id`, control/CID, and private source anchors;
- exact GIVEN precondition, fixture/baseline, reset, and cleanup;
- real user WHEN action, semantic target, and interaction modality;
- exact THEN state/data delta and final-state signature;
- required dimensions from `immediate_ui`, `selection_state`, `downstream_ui`,
  `persistence_reload`, `side_effect`, and `integrity`;
- negative/integrity checks and persistence boundary;
- invalid proxy outcomes that must not be used as an oracle;
- automation classification.

Navigation is behavior by default. Include destination, selected/current state,
back/up, repeated-action/idempotency, and integrity where source-defined.
Public specs stay implementation-agnostic; Android names, paths, resource keys,
packages, and owner traces stay in private `.trace/` artifacts.

## Test-Case Authoring

Write `test_case.md` / `pre_test_case.md` from the clauses. Each case must be
understandable by a human test author and executable by AutoTest after UI
alignment. Use explicit action/expected-result steps and preserve the
`clause_id` mapping in a small sidecar if the minimal HomeTrans testcase schema
only contains `case_name`, app metadata, and `test_steps`.

The test case must specify exact GIVEN/WHEN/THEN semantics, fixture/reset,
required pages/dialogs/routes, semantic control target and modality, exact
outcome dimensions, persistence observation, integrity/negative checks, and
cleanup. Do not include a guessed Harmony selector; Phase 2 binds the live
control and records a stable unique selector.

The HomeTrans extraction/testcase tool may materialize the prose into
`testcases.json`. That JSON is execution input, not a semantic oracle and not
coverage. Keep clause mappings, fixtures, selector bindings, and evidence refs in
a compact A2H sidecar rather than expanding the small testcase schema.

## Fixtures

`data_fixture_manifest.json` is mandatory for data-dependent pages or behavior.
Each `data_state_id` records exact state kind, record signature, seed/reset and
cleanup, consuming clauses, source trace, Android reference, and any platform
blocker. Distinct GIVEN states must not be collapsed into one grouped fixture.

For persistence cases, resetting/reseeding after the action is forbidden until
the required reload/relaunch observation completes.

## Hypium Boundary

Phase 1 writes no business Hypium. It may retain reusable harness support or
clearly labeled UI rendering smoke, but such artifacts use a separate UI-smoke
account and cannot cover functional/navigation clauses.

Business Hypium is written in Phase 3 by a test author only after AutoTest has
executed the same test case against the implemented app and saved its evidence
work package. The authored Python Hypium must then pass independently without
AutoTest, restore StateGuard cleanly, and pass fresh reviewer scrutiny.

## Planning And Review Gate

`clause_coverage.json` and `control_test_gate.json` map every atomic clause once.
Phase 1 statuses are planning/non-covering classifications such as
`testcase_planned`, `platform_external`, `manual_only`, `excluded`, or `blocked`.
They never imply business coverage.

Dispatch `a2h-test-reviewer` with `review_stage=phase1`. It checks requirement
completeness, atomic decomposition, fixture/reset identity, real outcome
semantics, required dimensions, invalid proxies, testcase executability, and
complete one-row-per-clause accounting. It does not certify live selectors,
AutoTest results, or business Hypium.

Reject a Phase 1 PASS if a test case relies on page/control existence, app
foreground, generic `saved/applied/handled/success/done`, synthetic
`Handled <CID>/<SPEC>`, a grouped fixture, or an unspecified real outcome.

## Runtime Hygiene

Phase 1 must not acquire a device lock, build/install Harmony, run dumps,
Hypium, AutoTest, screenshots, or target discovery. If a narrow offline tool is
needed, use the project-approved interpreter, never bare `python`/`python3`.
