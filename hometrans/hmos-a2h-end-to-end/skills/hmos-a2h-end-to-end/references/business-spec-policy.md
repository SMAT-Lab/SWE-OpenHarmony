# Business Spec Policy

Use this policy whenever generating requirements, business specs, Hypium tests, coverage matrices, or completion gates.

## Core Rule

Complete app-level business coverage is not page count and not navigation count. A business spec must describe user-visible behavior or data/configuration state change.

Navigation specs are useful only as reachability support. They must not count as business implementation completion.

## Required Roles

Every generated spec must carry one of these roles:

- `functional_ui_assertable`: real app behavior that can be driven and observed
  through the UI by AutoTest and/or deterministic Hypium replay.
- `functional_requires_fixture_or_platform`: real app behavior that needs seeded data, network mocks, permissions, OS/system UI, external apps, widgets, notifications, or other hooks before stable Hypium.
- `navigation_support`: entry reachability only. Do not count toward business completion.
- `ui_smoke`: static page-state/snapshot validation only. Do not count toward business completion.

## Functional Spec Criteria

A functional business spec should assert at least one of:

- state mutation after a user action
- persisted setting, location, source, list order, or API/config value
- changed summary text after selecting/editing data
- search/filter/loading/no-result/result behavior
- add/delete/reorder/list mutation behavior
- validation or error handling
- task scheduling/status that is visible in app UI
- information content completeness for legal/about/dependency pages

Opening a page and checking labels is insufficient unless the feature is explicitly an information-display feature.

## Minimum Output

For each app, produce:

- `business_spec.jsonl`: all business and support specs.
- `functional_business_spec.jsonl`: only `functional_ui_assertable` specs.
- `spec_index.json`: all specs with `spec_id`, `req_ids`, `pages`, `role`, `testability`, and `business_focus`.
- `functional-vs-navigation-audit.md`: count split and rationale.
- coverage matrix with counts for UI smoke, transitions, functional business, fixture/platform business, and navigation support.

## Business Test Gate

Decompose `functional_business_spec.jsonl` into stable atomic `clause_id` rows.
Phase 1 writes source-grounded GIVEN/WHEN/THEN test cases plus fixture/reset
contracts. It may retain reusable UI-smoke or shared harness scaffolding, but it
writes no business Hypium and guesses no live Harmony selector. Phase 2 uses the
same test cases to reach every surface, operate every real control through a
stable unique selector, repair missing UI/interaction entries, and freeze the UI.
`GUI_BOUND_PASS` and `SHELL_BOUND_EXPECTED_MISS` are shell proof, not business
coverage.

After Phase 3 implements the business logic, AutoTest executes and judges the
same test case on the frozen UI. Preserve its screenshots, UI trees, ordered
actions and values, observed outcome dimensions, fixture/cleanup information,
runtime identity, raw artifact paths, and natural-language judgment as a durable
evidence work package. A test author then uses the requirement, test case,
accepted selector, and this evidence to write ordinary Python Hypium. This is
semantic test authoring, not action-log conversion or generic code generation.
The Hypium must independently reproduce the GIVEN/action path, assert every real
outcome, pass with StateGuard clean, and pass independent review. AutoTest PASS,
`GOLD_VERIFIED`, `AUTOTEST_ONLY`, direct-route page opens, `navigation_support`,
UI smoke, Interaction Coverage, and generic feedback text do not count as
business pass evidence.

For `functional_requires_fixture_or_platform`, write the clause and exact
blocker; run it only after the required fixture/hook/platform is available.

## Completion Gate

Report business implementation complete only when:

- every GUI-observable functional clause has a complete AutoTest real-control
  evidence work package or an explicit platform/manual/excluded blocker,
- every claimed automated business row is `hypium_independent_pass` with the
  testcase, accepted selector path, authored Python Hypium, independent runtime,
  StateGuard, and reviewer evidence linked,
- every `AUTOTEST_ONLY` row is reviewer-approved, cites the valid AutoTest work
  package and the precise reason reliable independent Hypium is unavailable, and
  remains non-covering,
- fixture/platform clauses are implemented with exact fixtures/hooks or retain
  an explicit non-covering classification,
- navigation and static UI evidence are reported separately from business
  coverage.
