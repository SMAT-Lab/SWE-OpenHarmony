# Phase Agent Contracts

These are skill-local mirrors of the project-local A2H prompt contracts. They
are Markdown prompts, not executable agent configs. Read the dispatcher
(`../../SKILL.md`) for phase order and gates, then the relevant prompt before
spawning a phase agent.

Current 4-phase dispatch uses:

- `a2h-phase0-git-state.md`
- `a2h-requirements-agent.md`
- `a2h-android-behavior-agent.md`
- `a2h-android-behavior-worker.md`
- `a2h-spec-agent.md`
- `a2h-test-reviewer.md`
- `a2h-resource-audit-agent.md`
- `a2h-ui-align-agent.md`
- `a2h-visual-judge-agent.md`
- `a2h-ui-repair-agent.md`
- `a2h-implementation-agent.md`
- `a2h-code-reviewer.md`

Use the Claude Code `Agent` tool with `subagent_type` for agent dispatch. Keep each phase's
declared write set and exclusive resources when scheduling concurrent agents.

Related bundled resources:

- `../../env-requirements.json`
- `../phase1-spec-test-contract.md`
- `../phase2-ui-contract.md`
- `../../platform_context_query.py`
- `../../tools/test-tools/`

