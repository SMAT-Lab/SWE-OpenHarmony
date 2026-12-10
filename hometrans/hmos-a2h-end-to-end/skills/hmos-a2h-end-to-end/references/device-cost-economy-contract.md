# Device Cost Economy Contract

Device operations are expensive and scarce. Treat build/install, Hypium,
AutoTest, visual capture, Android behavior probes, and Interaction Coverage as
budgeted operations that must produce reusable artifacts.

## Cost Classes

- `free_static`: source reads, codegraph/homegraph, JSON/spec/test review
- `model`: LLM/code-review/visual-judge calls without device access
- `android_device`: Android install/capture/behavior probe
- `harmony_build_install`: hvigor build and HAP install
- `harmony_device`: Hypium, `uitest`, screenshots, dumps, probes
- `autotest`: AutoTest runner/model/device workflow

Before repeating a non-free activity, append a row to
`<work_dir>/loop_ledger.jsonl`.

## Preflight And Rerun Plan

Before build/install or device testing, record:

- changed source/spec/test-case/Hypium/fixture/resource files and hashes;
- affected clauses, routes, pages, controls, data states, and owner closure;
- valid cached evidence and skipped cases;
- exact build, cases, probes, captures, or reports to run;
- expected new information, stop conditions, and remaining budget.

Do not rerun unchanged inputs when durable evidence already answers the question.
A failing or timed-out case does not by itself justify a broader run. Finish the
planned discovery batch, persist all failures, classify owners, batch fixes, and
rerun only affected cases.

## Build/Install Economy

Build/install is the round boundary. Batch related edits, run static checks,
then build once and install once per target for the round. Rebuild only when
installed behavior inputs changed, prior evidence is incomplete, shared-owner
impact is unbounded, an explicit milestone/final regression is due, or the user
requests it.

Never use edit-one-file -> build -> install -> test micro-loops.

## Phase 2 AutoTest Economy

Phase 2 consumes the source-grounded test cases to validate all required UI
surfaces, selectors, and interaction entries before UI freeze. It is not an
optional fallback behind Hypium: business Hypium does not exist yet.

Reuse already valid interaction evidence when the same UI owner, selector,
fixture, build, and test case are unchanged. Otherwise select the smallest case
set that covers every invalidated or not-yet-accepted GUI-observable clause.
Missing/ambiguous controls must be exercised and repaired, not assumed from
source or element existence. Persist selector matches, actions, screenshots,
UI trees, and the UI-freeze result so Phase 3 does not need to rediscover them.

## Phase 3 AutoTest Economy

Finite budgets are mandatory: every Phase 3 case has a `soft_attempt_budget=3`
and `hard_attempt_budget=5`; Phase 3 has `soft_global_round_budget=12` and
`hard_global_round_budget=20`. The loop ledger records both counters. The soft
limit requires a new-information/owner justification; the hard limit is a
terminal blocker that stops the case or phase. Reassignment, retries under another tool, or a later
PASS must not reset or waive either counter.

After business implementation, AutoTest executes the same requirements-derived
test cases and verifies their real semantic outcomes. This is a required
front-half of authored business Hypium, not a substitute for it.

Select affected or not-yet-verified clauses from the impact map. Save a complete
evidence work package on the first useful run: ordered actions, selectors,
before/after screenshots and trees, observed values/deltas, result/rationale,
logs, fixture fingerprint, and cleanup. Reuse HomeTrans `summary.json`,
`task_results.jsonl`, event reports, screenshots/layouts, and logs when valid.
Do not rerun AutoTest merely to recover diagnostics that should already exist.

AutoTest PASS is non-covering until a test author writes ordinary Python Hypium
from the evidence and that case passes independently.

## Hypium Economy

Maintain `<work_dir>/implementation/test_impact_map.json` mapping app owners,
test-case IDs, clauses, controls, routes, fixtures, authored Hypium cases, and
shared-owner scope. A prior Hypium PASS remains valid unless changed inputs
intersect its declared dependencies.

Ordinary rounds run only affected cases plus minimal health smoke after a new
install. Full suites are limited to first baseline discovery, explicit
milestones, converged final regression, unbounded shared-owner invalidation, or
explicit user request. Use per-case or small-shard scheduling and persist each
result immediately with hashes, duration, failure signature, StateGuard result,
and evidence paths.

## Evidence Reuse

Every device operation must retain the evidence needed by later phases:

- screenshots and raw UI trees;
- ordered actions and resolved selectors;
- before/after semantic state signatures;
- observed values, counts, order, selection, persistence, and side effects;
- stdout/stderr/hilog and assertion stacks;
- route/transition information;
- fixture fingerprints and restore status;
- app/test-case/Hypium/spec/fixture hashes.

## No-Progress Stop

Stop and write a blocker when the same action runs twice with unchanged inputs
and produces no new artifact, failure signature, owner classification, or diff.
Use `SPEC_GAP`, `ANDROID_REFERENCE_BLOCKER`, `UI_SHELL_GAP`, `TEST_BUG`,
`HYPIUM_ENV`, `AUTOTEST_ENV`, or `NO_PROGRESS_LOOP_BLOCKED`.
