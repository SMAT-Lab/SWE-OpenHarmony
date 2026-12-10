---
name: hmos-a2h-end-to-end
description: "Claude Code dispatcher for the testcase-first gui-first-v1 Android-to-HarmonyOS pipeline: source-grounded atomic test cases, Phase 2 interaction acceptance and UI freeze, Phase 3 AutoTest outcome evidence, authored Python Hypium, and independent verification."
---

# HMOS A2H End To End

This entry skill is a dispatcher index. Keep phase logic in `references/` and
phase-agent prompts; do not run the pipeline from memory.

## Mandatory Reading Order

1. `references/dispatcher-core-contract.md`
2. `references/hypium-real-outcome-contract.md` before accepting any test,
   AutoTest result, Hypium, coverage claim, or Phase 3 PASS
3. `references/device-cost-economy-contract.md` before any non-free/device work
4. `references/progressive-disclosure-contract.md`
5. Phase-specific contracts when entering that phase:
   - Phase 1: `references/phase1-spec-test-contract.md`
   - testcase/AutoTest/Hypium chain:
     `references/gui-first-test-synthesis-contract.md`
   - Phase 2: `references/phase2-ui-contract.md`
   - business policy: `references/business-spec-policy.md`
   - visual audit: `references/visual-agent-audit.md`
6. The selected file under `references/phase-agents/` immediately before dispatch

## Non-Negotiable Rules

- Dispatch reasoning/editing subphases through the named `a2h-*` agents. In
  Claude Code use `Agent` with `subagent_type`. Prefer natural-language contracts
  and existing tools; keep scripts only for necessary device/external-tool
  bridges or narrow deterministic operations that existing tools cannot perform.
  Scripts never author or semantically approve business Hypium.
- Requirement completeness comes from Android source. Device observations verify
  high-risk behavior but do not define the inventory.
- The canonical test chain is requirements -> atomic test cases -> Phase 2 UI/
  selector/interaction acceptance -> UI freeze -> Phase 3 implementation ->
  AutoTest real-outcome evidence -> test-author-written Python Hypium ->
  independent Hypium PASS.
- Phase 1 writes no business Hypium and guesses no live Harmony selector.
- Phase 2 repairs all missing UI surfaces and interaction entries before freeze.
  Phase 3 must not change frozen component/build structure, layout/style,
  pages/dialogs/routes, selectors, control types, or interaction entries.
- AutoTest PASS, generated trajectories, `GOLD_VERIFIED`, `AUTOTEST_ONLY`, UI
  binding, feedback text, Interaction Coverage, or suite PASS cannot replace
  independent strong Hypium PASS.
- Hypium must assert real state/data outcomes. Page/control/foreground existence,
  constant truth, nonnegative counts, generic saved/applied/handled/success/done,
  synthetic handled markers, grouped fixtures, and post-action reseed are invalid
  substitutes.
- Non-free operations require input hashes, an affected-case rerun plan, cache
  checks, durable evidence, and target locks. Full suites are reserved for
  approved milestones, unbounded impact, or explicit request.
- A phase is complete only when its required artifact and verdict exist with
  current input evidence.

## Inputs

Required: `android_project_dir`, `harmony_project_dir`, `work_dir`.

Common optional inputs include mode, requirement paths, `ui_info_root`, empty
shell source, bundle/ability/package, explicit target/device pool/HDC path,
Android farm settings, AutoTest model/API/tool path, and resource converter.

## Phase Agents

Use `.claude/agents` or the skill-local mirrors under
`references/phase-agents/`.

- Phase 0: `a2h-phase0-git-state`
- requirements/Android verification: `a2h-requirements-agent`,
  `a2h-android-behavior-agent`, `a2h-android-behavior-worker`
- atomic clauses and test cases: `a2h-spec-agent`
- independent stage reviews: `a2h-test-reviewer`
- resources/UI/freeze: `a2h-resource-audit-agent`, `a2h-ui-align-agent`,
  `a2h-ui-repair-agent`; visual oracle uses `visual_judge_codex.py`
- business implementation, AutoTest evidence, authored Hypium verification:
  `a2h-implementation-agent`
- implementation review: `a2h-code-reviewer`

## Output

Return concise paths and verdicts for requirements/clauses/test cases, fixtures,
Phase 2 visual/interaction acceptance and UI freeze, Phase 3 AutoTest evidence
work packages, authored Python Hypium and independent runtime/reviewer results,
build/install, Interaction Coverage, cost savings, and classified blockers.
