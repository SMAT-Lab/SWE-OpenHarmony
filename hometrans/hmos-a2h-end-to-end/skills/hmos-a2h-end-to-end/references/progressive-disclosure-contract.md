# Progressive Disclosure Contract

The entry skill should stay small. Load the minimum contract surface needed for
the current decision, then stop.

## Dispatcher

Always read:

- `dispatcher-core-contract.md`
- `device-cost-economy-contract.md` before expensive operations
- `hypium-real-outcome-contract.md` before accepting test/coverage evidence

Read phase-specific files only when entering that phase. Read one phase-agent
file immediately before dispatching that agent. Do not load every agent prompt
up front.

## Phase Agents

Each phase agent must read:

- its own prompt
- the phase reference named by its prompt
- shared references that directly affect its output

Examples:

- Requirements reads business/spec policy only when extracting behavior roles
  and outcome dimensions.
- Spec agent reads phase1 spec/test, Hypium real outcome, device-cost economy,
  and business-spec policy.
- Test reviewer reads phase1 spec/test, Hypium real outcome, device-cost
  economy, generated tests, coverage ledgers, and only mapped spec/fixture rows.
- UI align reads phase2 UI, visual audit, and device-cost economy.
- Implementation reads implementation prompt, Hypium real outcome, device-cost
  economy, business-spec policy, and only the spec/test/fixture rows mapped by
  the current impact plan.
- Reviewer reads the rerun plan and impact map first, then only changed owners,
  invalidated cached evidence, and final/milestone full scope when required.

## Artifact-First Resume

Before redoing work, locate existing artifacts, compare current input hashes,
and decide `SKIP_CACHE_VALID`, `RUN_TARGETED`, `RUN_FULL_ALLOWED`, or `BLOCKED`.
An "already done" statement without artifact proof is invalid.

## Reference Placement

Put stable cross-cutting rules in `references/`. Keep phase prompts focused on
what that agent owns and which references it must read. Keep scripts for
deterministic checks, adapters, and external oracle bridges. Do not duplicate
large rule blocks across the entry skill and agents when a reference can be
cited.
