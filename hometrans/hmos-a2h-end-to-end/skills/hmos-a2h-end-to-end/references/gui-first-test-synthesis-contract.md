# Testcase-First GUI Verification Contract

This contract defines the business-test chain for `gui-first-v1`. The canonical
artifact begins as a source-grounded test case, not as Hypium and not as a
machine-generated trajectory.

## Canonical Flow

For every automatable atomic `clause_id`:

1. Phase 1 derives the requirement and clause from Android source, then writes a
   human-readable test case with exact GIVEN, WHEN, THEN, fixture/reset,
   persistence boundary, integrity checks, and source anchors.
2. The test case may be materialized through the small HomeTrans testcase
   tooling (`test_case.md` / `pre_test_case.md` -> `testcases.json`). This
   representation is an execution input, not coverage evidence.
3. Phase 2 uses the same test case to inspect every required page, dialog,
   route, selector, control, and interaction entry on the runnable Harmony UI.
   Missing UI surfaces or bindings are repaired before Phase 2 freezes the UI.
4. Phase 3 implements business logic without changing the frozen UI surface.
5. AutoTest executes the same test case against the real rendered controls and
   judges the source/spec-defined business outcome. It saves the action log,
   screenshots, raw UI trees, result, and judgment evidence as a work package.
6. A test author reads the requirement, test case, selectors, and AutoTest work
   package, then writes ordinary Python Hypium with the existing harness. This
   is semantic test authoring, not mechanical action-log conversion.
7. The Hypium case runs independently without AutoTest, asserts the same real
   outcome, restores state, and receives fresh read-only review. Only that
   independent PASS completes an automatable clause.
8. For a publishable benchmark task, the identical Hypium test, assertion,
   fixture/reset, and build profile pass on private gold and fail on the
   selectively excised base because the target business behavior is missing.

## Phase 1 Test Case

Each atomic test case records:

- `spec_id`, `clause_id`, and source anchors;
- one independently pass/fail acceptance result;
- exact GIVEN state, fixture identity, and reset/cleanup procedure;
- real user WHEN action and required interaction modality;
- semantic target without guessing a Harmony selector;
- exact THEN outcome and applicable dimensions: `immediate_ui`,
  `selection_state`, `downstream_ui`, `persistence_reload`, `side_effect`, and
  `integrity`;
- negative cases, unchanged-state checks, and persistence boundary when needed;
- whether the clause is automatable, platform-external, manual-only, excluded,
  or blocked.

One workflow may contain multiple clauses, but each independently observable
result keeps its own `clause_id`. A broad scenario, grouped fixture, or one
successful step cannot cover several unverified results.

## Phase 2 Interaction Acceptance And UI Freeze

Phase 2 proves that the test case can be driven through the intended UI. Every
automatable control must be rendered, actionable through its real modality, and
matched by one stable unique selector. Prefer application-owned `id`, `testTag`,
or accessibility identifiers; text selectors are acceptable only when stable
and unique. Coordinates are diagnostic evidence, never the final selector.

Phase 2 must add any missing page, dialog, route, control, selector, feedback
surface required by the source-grounded test cases. Business logic may still be
absent. Do not fabricate `saved`, `applied`, `handled`, success labels,
persistence mutations, or synthetic state merely to make the interaction look
successful.

After acceptance, write a UI-freeze artifact that covers component/build
structure, layout/style, pages/dialogs/routes, selector identifiers, control
types, and interaction entries. Phase 3 may not change these surfaces. A newly
discovered UI gap reopens Phase 2; it is not permission for a Phase 3 UI patch.

## AutoTest Evidence Work Package

AutoTest is the semantic exploration and gold-outcome verification step. Its
work package for each case should be compact and directly inspectable:

- test-case and `clause_id` reference;
- fixture/reset identity and target build/device identity;
- ordered actions against real controls and the selectors actually resolved;
- before/after screenshots and raw UI trees;
- observed values, selection, order/count, persistence, side effects, and
  integrity facts relevant to the expected outcome;
- runner result (`PASS`, `FAIL`, or `UNKNOWN`), judgment rationale, and logs;
- cleanup result and any instability or platform blocker.

Reuse HomeTrans runner/report outputs where available, including
`summary.json`, `task_results.jsonl`, screenshots, layouts, event reports, and
logs. A small sidecar may map those files to `clause_id`, selectors, fixtures,
and expected dimensions. Do not inflate the small HomeTrans testcase schema
with replay hashes or a second testing language.

AutoTest PASS alone is not business coverage. Its evidence guides the test
author and reviewer; it does not replace independent Hypium.

## Authored Python Hypium

The author must preserve the test case's semantics while expressing it through
stable selectors and deterministic observations. The case must:

- prepare the exact GIVEN state and use the same user-visible action;
- assert exact business values/deltas and every required outcome dimension;
- observe persistence before any reset/reseed;
- assert negative and integrity properties where required;
- restore the fixture and verify clean state;
- run independently of AutoTest and its model/judgment service.

Reject a case that can pass using only:

- `assertTrue(True)`, constant truth, or `count >= 0`;
- page, control, or app-foreground existence;
- `saved`, `applied`, `handled`, `success`, `done`, or similar proxy text;
- synthetic `Handled <CID>/<SPEC>` markers;
- one grouped fixture standing in for distinct GIVEN states;
- internal/direct APIs replacing a required GUI action; or
- reseeding after the action before persistence is observed.

A feedback message may be asserted only when it is itself source-proven product
behavior, and it cannot replace another available semantic outcome.

## Completion And Differential Gate

Every automatable clause ends in `hypium_independent_pass` or remains explicitly
blocked. AutoTest-only evidence, a UI binding, a planned test, a generated file,
suite-level PASS, or Interaction Coverage is non-covering.

Migration verification requires the authored Hypium case to PASS independently
with clean state and reviewer approval. Publication additionally requires:

```text
gold: build/setup/UI-nav/assertion = PASS
base: build/setup/UI-nav = PASS
base assertion = SEMANTIC_ASSERTION_FAILURE
base failure class = BUSINESS_BEHAVIOR_MISSING
```

Selector, fixture, launch, navigation, harness, timeout, environment, crash, or
unrelated failures are wrong-reason reds. Tests and their real runtime dependencies are packaged as a self-contained
Hypium payload. The packaging agent follows the actual test structure, and a
staged-tree run proves that the payload is complete.

## Script Policy

Natural-language contracts, raw evidence, authored tests, runtime results, and
independent review are authoritative. Prefer agents and existing tool interfaces
over new scripts. Keep a script only when it is needed to call a device or
external tool, or when a narrow deterministic operation cannot be expressed
reliably through the existing tools. Do not add scripts for artifact wrapping,
dependency manifests, trajectory conversion, business-Hypium generation,
semantic equivalence, or reviewer decisions.
