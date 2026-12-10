# Visual Agent Audit Contract

Use this contract when UI alignment quality must be judged from screenshots.
This contract is read-only and is superseded by the stricter per-state visual
judge prompt in `references/phase-agents/a2h-visual-judge-agent.md`; keep the
same PASS/FAIL semantics here for older callers.

## Inputs

Provide each visual-audit agent:
- Android screenshot as a local image.
- Harmony screenshot as a local image.
- Page id, Android activity/state, Harmony route.
- Optional Android/Harmony dump text only as supporting context. The screenshot
  is authoritative for visual similarity.

Visual-audit agents are read-only. They must not edit source files, resources,
tests, specs, or scripts, and must not run build, install, navigation, capture,
or device commands.

## Prompt Requirements

Start with a strict human-eye sameness check: would a reviewer believe these two
screenshots are the same product page in the same design system after a platform
port? If the answer is no at normal viewing size, return `FAIL` even if the
route, labels, and data state are correct.

Use a difference-first prompt. The agent must inspect the screenshots at normal
viewing size, list visible differences before choosing a verdict, and only then
return `PASS` or `FAIL`. Do not output `WARN`. Do not let correct text, routes,
selectors, Hypium, direct state launch, or business behavior outweigh visible
design mismatch.

Ask the agent to compare the two images directly and return:
- `verdict`: `PASS` or `FAIL`.
- `state_match`: whether the same page/state/dialog is shown.
- `layout_match`: toolbar, title, list/card structure, primary controls, scrolling state.
- `visual_style_match`: colors, typography scale, spacing, shape, elevation, icon treatment.
- `content_match`: visible labels, list rows, dialogs, empty/data state.
- `difference_inventory`: visible extra blocks, missing blocks, reordered sections, color palette shifts, font/weight shifts, icon/media substitutions, geometry, density/spacing, and action-affordance differences.
- `resource_mismatch_inventory`: visible icon/media/color/font/dimension differences that should be checked by the Resource Conversion/Audit Agent before repair.
- `blocking_mismatches`: concrete items that must be fixed before claiming UI alignment.
- `repair_guidance`: concise, actionable changes grouped by shared cause or page-local cause. Include the visible target, not only the suspected code file.

When a prompt contains multiple page/state pairs, return a page/state verdict
ledger first. Do not collapse the page ledger into a single overall verdict.
After the ledger, include `aggregate_gate`: `PASS` only if every page/state in
that batch is `PASS`, otherwise `FAIL`. The aggregate gate result must not
change individual `PASS` verdicts into failures.

## Severity Rules

Return `FAIL` when:
- One screenshot is blank or shows the wrong/lesser page/state.
- A required dialog/sheet/list/empty state is missing.
- The screenshots look like different designs at a glance.
- Primary navigation semantics differ, such as hamburger vs back arrow.
- Required action affordances are missing, invisible, or materially different.
- Major structure differs: top bar, primary actions, visible block count/order, list/card organization, first viewport density, drawer/header/menu/dialog geometry, or modal shape.
- Dominant color treatment, typography scale/weight system, icon family/contrast, media imagery, shape/elevation, or header treatment differs at the design-system level.
- Data/content differs in important item names, counts, order, selected state, or mock data.
- Text anchors pass but the screen plainly does not resemble Android.
- The difference inventory contains multiple page-level or design-system differences. Do not average these away with passing functional behavior.

Return `PASS` only when:
- Same page/state is visible.
- Major layout, visible block count/order, content hierarchy, primary action affordances, and design-system treatment match.
- Differences are limited to tiny antialiasing/font metric drift, one-off pixel shifts, minor shade differences preserving the same visual role, or host status/navigation-bar differences that do not alter app chrome or composition.

## Integration Rule

The main pipeline must treat any `FAIL` visual-agent verdict as aggregate
`UI_ALIGNMENT=FAIL`, even if Hypium text tests pass. The UI alignment completion
gate passes only when visual judgment is `PASS` for every required audited page.
Keep `PASS` page-states as accepted results; do not recapture, re-audit, or
repair them in later rounds by default. Do not use visual-agent reports to add
hidden evaluator information to generated migration artifacts.

When a visual audit fails, feed the agent's difference inventory,
`resource_mismatch_inventory`, and `repair_guidance` into the next
`visual_feedback_round_<n>` artifact. The artifact must carry `accepted_pass`
separately from `code_repair_scope`, `android_recapture_scope`, and
`context_or_pairing_scope`; only `code_repair_scope` goes to Harmony repair
agents. Do not ask the same or another agent to "make it more similar" without
passing concrete visual differences and screenshot paths.
If `resource_mismatch_inventory` is non-empty, run/update the Resource
Conversion/Audit Agent before any code repair worker edits pages.


