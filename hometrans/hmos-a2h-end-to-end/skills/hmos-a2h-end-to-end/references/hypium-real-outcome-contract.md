# Hypium Real Outcome Contract

Hypium is the final deterministic and independently runnable public self-test.
It verifies the behavior required by an atomic test case, not the existence of a
page or a convenient feedback string.

## Core Rule

For each automatable GUI-observable `functional_ui_assertable` or
`navigation_behavior` `clause_id`:

1. Phase 1 defines the requirement-derived test case and expected assertions.
2. Phase 2 makes its UI surfaces, stable selectors, and interaction entries
   complete, then freezes them.
3. Phase 3 implements business logic and has AutoTest execute that same test case
   against real controls, producing a durable evidence work package.
4. A test author uses the requirement, test case, selector map, and AutoTest
   evidence to write ordinary Python Hypium.
5. The Hypium case runs without AutoTest, passes with clean StateGuard restore,
   and receives independent review.

Only Step 5 completes the automatable clause. AutoTest PASS, a recorded GUI
trajectory, `GOLD_VERIFIED`, `AUTOTEST_ONLY`, Interaction Coverage, a generated
file, or suite-level PASS cannot substitute for independent Hypium PASS.

## Required Outcome Dimensions

Each clause/test row declares `required_dimensions`; the authored Hypium records
and asserts every applicable dimension:

- `immediate_ui`: visible value, summary, row, count, error, dialog, list, or
  status changes immediately after the action;
- `selection_state`: selected/current/checked/highlight state and peer
  deselection;
- `downstream_ui`: affected pages or dependent summaries refresh correctly;
- `persistence_reload`: value/data survives back navigation, relaunch, or
  force-stop/relaunch when persistence is required;
- `side_effect`: file, share, clipboard, scheduler, notification, external
  intent, permission, or another observable/fixture-backed platform effect;
- `integrity`: unrelated settings/data stay unchanged, invariants hold, and no
  duplicate/stale/invalid result is introduced.

Changing only the destination page does not cover selection, persistence,
downstream effects, or integrity.

## Phase 1 Assertion Plan

The Phase 1 test case or its small clause sidecar records:

- `spec_id`, atomic `clause_id`, and source anchors;
- exact GIVEN fixture/baseline/reset identity;
- real user WHEN action, semantic target, and interaction modality, without
  guessing a Harmony selector;
- exact expected state/data delta and final-state signature;
- required dimensions, negative/integrity checks, and persistence boundary;
- invalid proxy outcomes rejected for the clause;
- automatable or explicit platform/manual/excluded/blocked classification.

Phase 1 writes no business Hypium and earns no business coverage.

## AutoTest Evidence Before Authoring

AutoTest must execute the same test case against the implemented app and retain
ordered actions, resolved real controls, before/after screenshots and UI trees,
observed semantic values/deltas, runner result and rationale, logs, fixture
fingerprint, and cleanup result. This evidence lets the author reproduce the
real path and lets a reviewer compare the authored test with the requirement.
It is not itself the final test.

## Authored Hypium Requirements

The ordinary Python Hypium case must:

- set up the exact GIVEN state and drive the intended real UI action;
- use a stable selector accepted in Phase 2;
- assert exact values/deltas rather than generic success;
- cover every required outcome dimension;
- observe persistence before any reset or reseed;
- assert negative and integrity behavior when required;
- use isolated fixture/reset logic and verify clean restore;
- run independently of AutoTest and its model/judgment service;
- retain readable `clause_id` and test-case traceability for review and
  self-contained staged packaging.

Examples:

- settings: assert checked/summary value, affected downstream behavior, relaunch
  persistence, and unrelated settings unchanged;
- sort/filter/search: assert selection plus exact membership/order/count,
  empty/no-result state, and reset behavior;
- create/edit/delete: assert row data/count/order, validation refusal,
  persistence after relaunch, and no duplicates/stale rows;
- navigation: assert destination signature, active item, back/up return, and
  repeated-action idempotency.

## Forbidden Weak Oracles

A test is `TEST_BUG` if it can pass using only:

- `assertTrue(True)`, constant truth, a tautology, or `count >= 0`;
- page/control/app-foreground existence;
- `saved`, `applied`, `handled`, `success`, `done`, or similar feedback text;
- synthetic `Handled <CID>/<SPEC>` markers;
- a grouped representative fixture instead of the exact GIVEN state;
- implicit shared state or run order;
- an internal/direct API in place of a required GUI action; or
- a post-action reseed before persistence is observed.

A feedback/status message may be asserted only when Android source proves it is
real product behavior, and it cannot replace another available semantic
state/data assertion.

Implementation must not invent behavior to satisfy a weak test. Fix the test to
match the source-grounded outcome first.

## Coverage And Publication Gate

Each automatable clause has one covering terminal status:
`hypium_independent_pass`. Platform-external, manual-only, excluded, and blocked
clauses stay explicit and non-covering. Plans, Phase 2 interaction evidence,
AutoTest evidence alone, UI smoke, and Interaction Coverage remain supporting
artifacts only.

A migration Phase 3 PASS requires the authored case to pass independently with
StateGuard clean and independent reviewer approval. A publishable benchmark task
also runs the identical Hypium code, assertion, fixture/reset, selectors, and
build profile on gold and selectively excised base:

```text
gold build/setup/UI-nav/assertion = PASS
base build/setup/UI-nav = PASS
base assertion = SEMANTIC_ASSERTION_FAILURE
base failure class = BUSINESS_BEHAVIOR_MISSING
```

A selector, fixture, launch, navigation, harness, timeout, environment, crash,
or unrelated failure is a wrong-reason red and blocks publication.
