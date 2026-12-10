# Agent Phase Map

This file maps the current four-phase `gui-first-v1` pipeline to project-local
agent contracts. The testing method is testcase-first; phase names do not imply
that Hypium is authored before live GUI verification.

## Flow

```text
Phase 0  Setup
Phase 1  Source requirements + atomic clauses + human-readable test cases
Phase 2  UI alignment + selector/interaction acceptance + UI freeze
Phase 3  Business implementation + same-case AutoTest + authored Hypium + verification
```

## Agent Contract Map

| Phase / step | Agent contract | Device cost | Required gate |
|---|---|---|---|
| P0 setup | `a2h-phase0-git-state.md` | none | shell, manifests, preflight, `phase0.json` |
| P1 requirements | `a2h-requirements-agent.md` | none | source-grounded `hmos_requirement.md` and complete control/behavior inventory |
| P1 Android verification | `a2h-android-behavior-agent.md` -> `a2h-android-behavior-worker.md` | affected Android cases only | high-risk source claims verified and workers torn down |
| P1 clauses/test cases | `a2h-spec-agent.md` | none | atomic clauses, GIVEN/WHEN/THEN, fixtures/reset, `test_case.md` / `pre_test_case.md`, planning ledger; no business Hypium |
| P1 review | `a2h-test-reviewer.md` | none | requirement, clause, fixture, action, and real-outcome completeness; no business coverage verdict |
| P2 resources | `a2h-resource-audit-agent.md` | none | required resources and launcher wiring accepted |
| P2 UI/interaction acceptance | `a2h-ui-align-agent.md` | bounded Harmony and missing Android captures | visual acceptance plus every automatable test case's page/route/control, stable selector, and interaction entry exercised |
| P2 visual judge | `a2h-visual-judge-agent.md` through `scripts/visual_judge_codex.py` | offline/read-only Codex vision | per-state verdict and summary |
| P2 repair | `a2h-ui-repair-agent.md` | none; dispatcher recaptures affected states | scoped repair and re-acceptance |
| P2 freeze review | `a2h-test-reviewer.md` | none | complete UI-freeze artifact; missing UI reopens Phase 2 |
| P3 implement/evidence/test | `a2h-implementation-agent.md` | affected build/install/AutoTest/Hypium cases | business-only edits; same test case AutoTest evidence; test-author-written Python Hypium; independent PASS and StateGuard clean |
| P3 evidence review | `a2h-test-reviewer.md` | none | per-clause semantic and runtime evidence; publishable differential when applicable |
| P3 code review | `a2h-code-reviewer.md` | none | implementation/API/regression review |

## Test And Coverage Rules

- Phase 1 writes test cases, not business Hypium, and does not guess Harmony
  selectors.
- Phase 2 uses those test cases to find omissions, operate real controls, bind
  stable unique selectors, and freeze all UI structure and interaction entries.
  It may observe missing business behavior but must not manufacture success.
- Phase 3 implements only business logic behind the frozen UI. A UI gap reopens
  Phase 2 instead of being silently patched in Phase 3.
- AutoTest executes and judges the same test case after implementation. Preserve
  its screenshots, UI trees, actions, values/deltas, logs, fixture, cleanup, and
  rationale as a durable evidence work package.
- A test author uses the requirement, test case, accepted selector, and AutoTest
  evidence to write ordinary Python Hypium. This is semantic authoring, not
  mechanical trajectory conversion.
- An automatable clause is complete only after that Hypium runs independently,
  asserts the real outcome, passes with StateGuard clean, and passes independent
  review. AutoTest PASS and suite-level summaries are supporting evidence only.

## Cost-Aware Dispatch

1. Perform source/static work and review first.
2. Run Android verification only for high-risk source-derived behavior.
3. In Phase 2, batch affected build/install/capture and AutoTest interaction
   acceptance; cache durable evidence.
4. In Phase 3, run AutoTest for the affected test cases after implementation,
   then independently run only the affected authored Hypium cases.
5. Use full suites only at an approved milestone, for unbounded shared impact,
   or by explicit request.

Every non-free run requires current input hashes, a rerun plan, cache check,
explicit target lock, and durable result. AutoTest is mandatory where the phase
contract requires it; it is not a fallback behind prewritten business Hypium.

## Script Policy

Deterministic tools may parse/materialize test cases, schedule runs, collect
artifacts, compare hashes, scan obvious forbidden syntax, package dependency
closure, and build reports. They must not generate business assertions from GUI
actions or decide semantic requirement/test equivalence in place of the test
author and reviewer.

## Shared Git And Failure Rules

- Treat the Harmony repo as the product surface and `<work_dir>` as the artifact
  surface. Do not commit captures/logs unless the repo already tracks that class.
- Require Phase 0 git/run state before project edits.
- Checkpoints record phase, commit when applicable, input hashes, gate results,
  artifact paths, and intentional dirtiness.
- On failure, record the classified failure and diff; do not cross a phase gate
  with missing evidence.
- Phase labels for milestone commits are: setup; requirements + clauses + test
  cases; UI shell + interaction acceptance + freeze; implementation + evidence +
  authored tests.

## Visual Failure Routing

Classify each failed visual state before repair as `code_repair_scope`,
`android_recapture_scope`, or `context_or_pairing_scope`. Only the first goes to
`a2h-ui-repair-agent`; refresh evidence for the other two before judging again.
