# Phase 2 UI Contract

This is the canonical Phase 2 UI alignment contract. If an agent prompt repeats
or conflicts with this file, this file wins unless the user explicitly overrides
the threshold for the current run.

## Required Gate

`UI_ALIGNMENT=PASS` requires all of:

- App identity: launcher icon, `app_name`, and main ability label are the target app, not template defaults.
- Full state coverage: every in-scope Android `state_id` has a matching Harmony screenshot and dump, or an explicit `SKIPPED` artifact with proof.
- State correspondence and freshness: Harmony is captured in the same state as Android; stale direct launches are recaptured with fresh wants.
- Reference comparability: Android screenshot/XML is app UI, same state, same interaction surface, and not launcher/system/wrong/data-poor.
- Fixture parity: data-rich states match Android `view.xml` counts, order, values, and signatures.
- Resource gate: visible Android strings/colors/dimensions/icons/media/fonts are converted and consumed through Harmony resources, or a documented substitution is accepted by the visual gate.
- Deterministic layers pass or are explicitly accepted: `structure_diff`, `text_diff`, `resource_diff`, `geometry_diff`, `control_inventory_alignment`, testcase-first `gui_binding_gate`, the `phase2_reachability_probe` compatibility projection, and metric prefilter.
- Testcase-first interaction acceptance: every Phase 1 requirements-derived GUI-observable test case is exercised by an AutoTest/GUI agent against the real rendered controls, and all required pages, dialogs, routes, controls, and interaction entries pass.
- Stable automation selectors: every automated control resolves to exactly one current node through a stable selector, preferring id/testTag/accessibility; screen coordinates are never the final selector.
- Phase 3 handoff: every test case whose UI shell passes while its real business outcome is deferred is present in `phase3_gui_binding_replay_handoff.json`; it is not business coverage.
- Visual judge PASS or cache-valid prior PASS for states requiring human-like judgment. Before freeze, every deferred/selected state receives one uncached final sampling PASS; cache-valid evidence cannot skip that final sampling gate.
- Independent Phase 2 review: dispatch `a2h-test-reviewer`; its artifact must identify that reviewer, declare `independent: true`, and return `verdict: PASS` before freeze.
- Resource completion uses exact machine fields: `resource_gate == PASS` and `launcher_icon_wired == PASS`; `SKIPPED`, `BLOCKED`, `FAIL`, missing, or differently spelled values block completion.
- UI freeze: `<work_dir>/ui_alignment_eval/ui_freeze.json` records `status: FROZEN` and the accepted UI surface only after all preceding gates pass.
- Finalization is performed by `scripts/phase2_checkpoint.py`, which verifies current input identity plus exact artifact references/hashes for visual, reviewer, resource, and freeze gates before deterministically writing the Phase 2 PASS checkpoint and manifest projection.

Text-only checks, page-open smoke, direct `state_id` launch success, Hypium, or
source explanations cannot override a Phase 2 UI failure. Conversely,
code/XML/metric differences are not independent failure reasons when the
screenshots are visually acceptable and no required visible content, control,
action, or testcase surface is missing, dead, or paired to the wrong state.
Interaction acceptance proves the UI shell and entry wiring only; it cannot be
reported as business coverage or business completion.

## Testcase-First Interaction Acceptance

Phase 2 consumes the complete Phase 1 requirements-derived test-case inventory.
Every case classified as GUI-observable must be accepted individually, including
cases whose persistence, data, backend, or other business outcome will be
implemented in Phase 3. Clause/control inventories are supporting inputs, not a
substitute for testcase coverage.

For every GUI-observable test case, Phase 2 must:

1. Establish the specified fixture/baseline/reset state and identify the expected page, dialog, route, controls, modality, and shell-level transition.
2. Use the configured AutoTest/GUI agent to reach and inspect every required page, dialog, menu, sheet, route, and other interaction surface in the case.
3. Resolve each automated control to exactly one current rendered node. Selector priority is stable id/resource id/testTag/accessibility label, followed by another stable semantic selector only when unique. Text may be used only when unique and stable. Bounds or coordinates may help diagnose a node but must never be the final selector.
4. Perform the real control action (`tap`, `long_press`, typing, or source-derived gesture) through that selector. After the testcase begins, direct route/state launch, `aa start`, source-level handler calls, synthetic state changes, or coordinate-only taps cannot substitute for operating the control.
5. Verify the required UI shell effect: the expected page/dialog/route appears, the correct control type/state is rendered, or the intended interaction entry is demonstrably reached. If a surface, selector, control type, route, or entry is missing/dead/mis-wired, repair it in Phase 2 and rerun the affected test case.
6. Defer a business outcome only when the UI shell portion is genuinely operable. Do not fabricate `applied`, `saved`, `handled`, success labels, persistence mutations, or mock business results to make acceptance pass.

Write `<work_dir>/ui_alignment_eval/gui_binding_gate.json` using the existing
bridge-compatible filename, with `contract_version:
testcase-first-interaction-v1`. Keep the evidence concise: `testcase_id`, source
or requirement anchors, fixture/setup identity, required surfaces, each control's
stable selector and match count, modality/action sequence, observed UI effect,
expected Phase 3 outcome when deferred, evidence paths, and verdict. The verdict
is one of:

- `TESTCASE_UI_PASS`: all required shell surfaces and real-control actions pass.
- `TESTCASE_UI_PASS_OUTCOME_DEFERRED`: the shell passes, while a specifically identified real business outcome remains for Phase 3.
- `TESTCASE_UI_FAIL`: a required surface/control/selector/route/interaction entry is missing, ambiguous, dead, or mis-wired.
- `BLOCKED`: the case cannot be run with the available fixture/platform evidence.

Write `<work_dir>/ui_alignment_eval/phase3_gui_binding_replay_handoff.json`, even
when `entries` is empty. The filename remains for visual-bridge compatibility;
its entries are testcase handoffs, not generated trajectories. Copy each
`TESTCASE_UI_PASS_OUTCOME_DEFERRED` case with its testcase id, setup, selectors,
action sequence, evidence paths, requirement anchors, and exact Phase 3 outcome
to implement and verify. `phase2_reachability_probe.json` remains only a concise
compatibility projection and must declare `business_coverage_count: 0`.

Phase 2 must not invoke or depend on a trajectory-to-Hypium generator, a broad
semantic validator, trajectory conversion, or a large mandatory hash schema.
Existing visual-cache hashes may still be used only for incremental visual
rerun and no-progress decisions.

## UI Freeze and Phase 3 Boundary

After the visual, resource, fixture, deterministic, and testcase-interaction
gates all pass, write `<work_dir>/ui_alignment_eval/ui_freeze.json` with:

- `status: FROZEN` and the accepted testcase ids;
- the frozen page/dialog/menu/sheet set and route graph;
- frozen `build()` structure and layout/style owners;
- each frozen control's id, stable unique selector, control type, modality, and interaction entry;
- the rule that Phase 3 may implement business/data/state logic behind these entries but may not redesign or replace the frozen UI surface.

The freeze is a Phase 2 completion condition. Phase 3 must not change frozen
`build()` structure, layout/style, pages, dialogs, routes, selectors, control
types, or interaction entries. If Phase 3 discovers a missing or incorrect UI
surface, selector, control, route, or entry, it must stop and return that scoped
gap to Phase 2; Phase 2 repairs, reruns affected visual and testcase gates, and
rewrites the freeze artifact.

## Triage Buckets

Every non-PASS state or testcase must be in exactly one bucket:

- `code_repair_scope`: valid reference/pairing or testcase setup; real Harmony UI/resource/mock/layout/control/route/selector/interaction-entry issue with actionable blocking evidence.
- `android_recapture_scope`: missing/stale/wrong Android screenshot/XML, wrong or lesser interaction state, or data-poor reference for a required populated state.
- `context_or_pairing_scope`: wrong state pair, missing Harmony dump, missing/mismatched diffs, testcase/setup mismatch, or missing source/resource context.
- `accepted_minor_drift`: non-blocking visual drift only; never excuses an interaction-acceptance failure.
- `VISUAL_JUDGE_OUTPUT_INVALID`: judge output violates schema or lacks actionable blocking evidence after one retry.

Only `code_repair_scope` may be sent to `a2h-ui-repair-agent`.
`TESTCASE_UI_PASS_OUTCOME_DEFERRED` is a testcase verdict, not a repair bucket;
keep it for Phase 3 without claiming business coverage.

## Blocking Versus Drift

Blocking major differences include:

- wrong/lesser/empty/substituted state, blank page, missing main content, missing dialog/menu/sheet, missing scroll content, or severe overflow
- missing, invisible, dead, mis-wired, or materially different user action affordances
- missing or wrong visible icons/resources that define row/action meaning
- primary navigation semantic mismatch, wrong selected/current/checked state, or wrong route/back/up outcome
- missing or ambiguous stable selector, coordinate-only final selector, wrong control type, or missing testcase interaction entry
- gross component-family, app chrome, drawer/menu/dialog, density, typography, shape/elevation, media/header, or first-viewport composition mismatch
- data/content count, order, value, selected state, or fixture signature mismatch
- deterministic blocking findings from structure/text/resource/geometry/control/testcase-interaction artifacts

Accepted minor drift includes small antialiasing/font metric differences,
one-off pixel shifts, small row/divider/FAB/toolbar offsets, minor shade/tint
differences, host bars, and system IME/keyboard chrome when app focus/overlay is
correct. Minor drift becomes blocking only when its combined effect changes page
identity, component hierarchy, content/action visibility, product identity, or
first-glance design-system impression.

## Data References

When Android baseline is empty/data-poor but the manifest requires populated,
boundary, error, or loading references, use storage-first seeded capture:

1. Inspect Android source storage shape: SQLite/Room/ContentProvider, preferences/DataStore, files/cache blobs, repository cache, network cache, or debug hook.
2. Prefer resettable app-data injection into the stock package or a temporary package.
3. Use a copied Android source variant only when direct storage injection is infeasible or a prepackaged/source seed hook is required.
4. Never edit canonical `android_project_dir`; never use seeded references as behavior-verify ground truth.

Record seed plan, source anchors, command or patch evidence, record signatures,
capture paths, and cleanup status.

## Repair Loop and Cost Rules

- Default `visual_repair_max_rounds=3`; lower user caps win, higher caps require explicit user instruction.
- One repair round = one feedback artifact, batched repair for all current `code_repair_scope`, one build/install, one scoped capture/dump, one scoped gate, and affected testcase reruns. Do not split one owner repair into micro-rounds.
- Cluster repairs by shared owner/resource/mock/control cause; do not repair one page at a time.
- Do not re-capture, re-judge, or rerun cache-valid PASS states/testcases unless a changed owner/resource/mock/control/selector invalidates that exact evidence.
- Do not spend repair rounds on polish-only drift when deterministic data/control/testcase-interaction layers are clean. Deferred business outcomes go to Phase 3, not a Phase 2 business-repair round.
- Stop on budget exhaustion or unchanged state/owner/failure signatures; write `visual_budget_stop_round_<n>.json` or `loop_blocker_round_<n>.json`.
- At budget stop, split remaining issues into `visual_blocker_unacceptable` and `accepted_minor_drift`. If only accepted minor drift remains, Phase 2 may pass with the drift ledger cited.
- Do not enter Phase 3 after Phase 2 failure unless the user explicitly accepts degraded UI for that run.

## Visual Judge

Visual judgment continues to use the bundled `visual_judge_codex.py` bridge,
which invokes `codex exec --image <android> --image <harmony> -m gpt-5.5` once
per selected state and validates the required text schema. Do not self-judge
screenshots or replace the bridge with a Claude-vision subagent. Non-schema
JSON, fenced markdown, free-form prose, missing fields, or a real UI FAIL
without actionable blocking evidence is invalid. Retry once with missing
context; if still invalid, route to `VISUAL_JUDGE_OUTPUT_INVALID`, not repair.

The final judge question is visual acceptance of paired screenshots after normal
platform differences are accounted for. XML, code, resources, metrics, and
deterministic diffs confirm state identity, required visible content/control
presence, and repair routing; they do not fail a visually acceptable page solely
because implementation structure differs. A deferred Phase 3 business outcome
is testcase handoff context, not a Phase 2 visual assertion.
