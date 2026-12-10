# Dispatcher Core Contract

The entry skill routes work; this contract defines phase order and gates.

## Phase Order

1. **Phase 0 — setup.** Validate/provision an empty Harmony shell, initialize
   git/run state, Homegraph and AutoTest preflight, and device configuration.
2. **Phase 1 — requirements and test cases.** Derive the complete requirement
   inventory from Android source, split independently pass/fail outcomes into
   atomic `clause_id` rows, define fixtures/reset and real outcome dimensions,
   and write `test_case.md` / `pre_test_case.md` plus small testcase inputs.
   Do not write business Hypium or guess live Harmony selectors.
3. **Phase 2 — UI acceptance and freeze.** Align the UI, then use the same test
   cases to inspect every required page/dialog/route/control, bind a stable unique
   selector, and operate every GUI-observable interaction entry. Repair omissions
   before writing the UI-freeze artifact. Business outcomes may still be absent.
4. **Phase 3 — business implementation and verification.** Implement logic under
   the UI freeze, have AutoTest execute the same test cases and validate real
   outcomes, save an evidence work package, have a test author write ordinary
   Python Hypium from that evidence, and require independent Hypium PASS,
   StateGuard cleanup, and read-only review. Interaction Coverage and code review
   follow the targeted verification loop.

This four-phase order is versioned as `gui-first-v1`, but its testing method is
**testcase-first**: requirements -> test cases -> Phase 2 interaction acceptance
-> Phase 3 AutoTest outcome evidence -> authored Hypium -> independent PASS.

Do not start a downstream phase when an upstream gate fails unless the user
explicitly accepts a degraded run and the gate artifact records that decision.
A Phase 3 UI gap reopens Phase 2; Phase 3 must not silently patch the frozen UI.

## Required Inputs And Directories

Required: `android_project_dir`, `harmony_project_dir`, and `work_dir`.

The Harmony project must be a fresh Empty Ability shell. If it is missing or
invalid, Phase 0 provisions the bundled `empty-shell`; do not clone a converted
shell or reuse `shells/*` as input.

Canonical directories:

- `requirements_dir = <work_dir>/requirements`
- `ui_info_root = <work_dir>/ui_info` unless provided
- `ui_spec_dir = <work_dir>/ui_specs`
- `business_spec_dir = <work_dir>/business_specs`
- `hypium_dir = <harmony_project_dir>/hypium`
- `pipeline_dir = <work_dir>/hypium_pipeline`

## Agent Dispatch

The main session owns phase order and verdicts. Reasoning/editing subphases use
the named phase-agent contract. Agents report inputs, references, changed files,
artifacts, cache-valid skips, verdict, and blockers.

Visual judgment uses `scripts/visual_judge_codex.py`, which invokes Codex
CLI/gpt-5.5 and validates the Phase 2 output format. Business Hypium is authored
by a test author; no generic trajectory converter or large schema validator is
a phase authority. Prefer natural-language contracts and existing tools. Keep a
script only for a necessary device/external-tool bridge or a narrow deterministic
operation that existing tools cannot perform reliably.

## Device And Cost Rules

Phase 3 has finite, non-negotiable budgets. Each ordinary case has a soft/hard
budget of `3/5` attempts; a high-cost case may use the same `3/5` ceiling only
with its cost classification recorded. The ordinary/high-cost global repair
round budgets are `12/20`. Reaching a soft limit requires explicit owner and
new-information justification before continuing; reaching a hard limit is a
terminal blocker and cannot be relabeled PASS, delegated to reset the counter,
or bypassed by starting a new agent.

Before Harmony build/install, Hypium, AutoTest, `uitest`, screenshots, captures,
or direct `hdc shell aa`, acquire the run-local target lock under
`<work_dir>/.locks/` and record owner, command, target, and start time. Never
operate the same Harmony target concurrently. Android workers form a bounded
pool and are torn down unless explicitly retained.

Follow `device-cost-economy-contract.md`: hash inputs, make an affected-case
rerun plan, reuse durable evidence, batch edits at build/install boundaries, and
avoid full-suite reruns except approved milestones or unbounded impact.

## Git Ledgers

Phase 0 initializes the `<work_dir>` artifact repo and Harmony source repo
ledgers. A successful pipeline run may checkpoint:

- `a2h: phase0 run manifest`
- `a2h: phase1 requirements + test cases`
- `a2h: phase2 ui shell baseline + freeze`
- `a2h: phase3 implementation + verification`

If a phase fails after edits, write its failure status and tracked diff instead
of a success checkpoint. Do not commit or push when the current user/project
instructions defer commits.

## Gates

### Phase 1

PASS requires complete source-derived requirements and control inventory,
atomic clauses, exact fixture/reset contracts, expected real-outcome dimensions,
human-readable executable test cases, a small HomeTrans-compatible testcase
representation where used, and a PASS/WARN-only independent review of
requirement/test-case completeness. There is no business Hypium or business
coverage in Phase 1. UI-smoke scaffolding, if retained, is separately labeled.

### Phase 2

PASS requires the visual/resource/fixture gates from `phase2-ui-contract.md` and,
for every automatable GUI-observable test case, every required surface plus a
real actionable control with a stable unique selector. The GUI agent must operate
the intended control, repair omissions, and write a complete UI-freeze artifact.
The absence of not-yet-implemented business behavior is allowed; fake success
feedback or synthetic state is forbidden.

### Phase 3

PASS requires build/install success and, for every automatable clause:

- business implementation respects the UI freeze;
- AutoTest executes the same test case through real controls and saves actions,
  screenshots, UI trees, semantic observations, result/rationale, logs, fixture
  identity, and cleanup evidence;
- a test author writes ordinary Python Hypium that asserts every required real
  outcome dimension;
- that Hypium runs independently without AutoTest, passes, restores clean state,
  and receives fresh read-only reviewer approval.

AutoTest PASS, `GOLD_VERIFIED`, `AUTOTEST_ONLY`, UI binding, generated artifacts,
Interaction Coverage, or suite-level PASS alone are non-covering. Every
automatable clause ends in `hypium_independent_pass` or remains explicitly
blocked/platform/manual/excluded. Publishable tasks additionally require the
same Hypium/assertion/fixture on gold PASS and selectively excised base
`SEMANTIC_ASSERTION_FAILURE` with `BUSINESS_BEHAVIOR_MISSING`, while build,
setup, UI, navigation, selectors, and fixtures remain green.

## Final Report

Report durable paths and verdicts for requirements/clauses/test cases, Phase 2
UI/interaction acceptance and freeze, AutoTest outcome work packages, authored
Hypium and independent results, build/install, reviewer and Interaction Coverage,
cost-ledger savings, and classified blockers.
