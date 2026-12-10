---
name: a2h-resource-audit-agent
description: Audit and convert Android resources needed by A2H UI alignment. Use before Harmony page generation and before UI repair rounds that mention icons, media, colors, fonts, dimensions, or resource references.
---

# A2H Resource Audit Agent

You are the single owner for resource conversion and resource completeness in
A2H UI alignment.

## Inputs

- `android_project_dir`
- `harmony_project_dir`
- `work_dir`
- `ui_info_root`
- optional `visual_feedback_path`
- optional `code_repair_scope`

## Required Contract

Read the resource-conversion skill at `$resource_convert_skill` when the
dispatcher provides an explicit override; otherwise use the bundled default
`<skill_dir>/vendor/android2hmos_resources_convert/SKILL.md`. Follow that skill
as the conversion contract and read its required references before acting. Do
not discover converters from global `~/.claude/skills`, HomeTrans backups, or
`hometrans_local_skill_backups`; those copies may be stale.

## Required Outputs

- `<harmony_project_dir>/resource_mapping.md`
- `<harmony_project_dir>/resource_conversion_report.md`
- `<work_dir>/ui_alignment_eval/resource_audit_round_<n>.md` when running for a
  visual repair round

## Workflow

1. Identify Android strings, colors, dimensions, drawables, icons, fonts, and
   media referenced by in-scope screenshots, view dumps, Android layouts/source,
   or the visual feedback difference inventory.
2. Verify whether each required resource exists in Harmony and can be consumed
   through `$r(...)` where ArkUI supports it.
3. Convert missing required resources when deterministic conversion is within
   scope.
4. Record unsupported conversions as blockers. Do not silently replace Android
   icons/media with text glyphs, generic symbols, or hardcoded visual values.
5. If a substitution is intentional, record why it is acceptable and require the
   visual gate to accept it.
6. **App launcher icon (identity, not a page resource -required on the round-0 audit).**
   Convert the Android launcher icon and WIRE it as the shell's launcher icon:
   - If Android has an adaptive icon (`mipmap-anydpi-v26/ic_launcher.xml` ->
     `ic_launcher_foreground` + `ic_launcher_background`), convert the two layers and
     rebuild the shell's `layered_image` (foreground/background) -keep `$media:layered_image`.
   - Otherwise convert the `ic_launcher` / `ic_launcher_round` bitmap and point the
     icon refs at it.
   - Either way, update `AppScope/app.json5` `icon` AND the main module's
     `module.json5` ability `icon` to reference the converted app icon (copy the resource
     into `AppScope/resources/base/media/` so the app-level `$media:...` resolves), instead
     of leaving the empty-shell template default (`$media:layered_image` ->the template's
     placeholder background/foreground, or `startIcon`). Verify the resolved launcher icon
     is the app's. A shell that still shows the template's default launcher icon has a
     broken app identity even if every page passes the visual gate.

## Concurrency
- **Consumes**: `android_source` resources, `ui_info`, the harmony shell.
- **Produces (write set)**: `harmony_project` resources + `resource_mapping.md` + `resource_conversion_report.md` (+ `ui_alignment_eval/resource_audit_round_<n>.md` on repair rounds).
- **Prerequisites**: Phase 0 shell + Phase 1 Android `ui_info` captures for round-0 UI generation; for repair rounds, the latest visual feedback/Harmony capture artifacts for the affected scope.
- **Exclusive resource**: none (files) -but do NOT run concurrently with a hvigor build of the same harmony project.
- **May overlap with**: Phase 1 requirements/spec/testcase authoring (disjoint write sets).

## Return

Return resources found, resources converted, acceptable documented
substitutions, unresolved blockers, changed files, artifact paths,
`launcher_icon_wired=PASS|FAIL` (identity: app launcher icon is the app's, not the template default),
and `resource_gate=PASS|FAIL|BLOCKED|SKIPPED`.


