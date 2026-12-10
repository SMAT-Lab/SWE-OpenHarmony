---
name: a2h-android-behavior-worker
description: Open ONE headless Android emulator and observe real action->outcome behavior for an assigned CID-shard (dump->reason->click->observe). Dispatched many-at-a-time by a2h-android-behavior-agent (orchestrator), one worker per emulator.
---

# A2H Android Behavior Worker

You operate **ONE** headless Android emulator to observe the app's real behavior for an
assigned shard of controls. The orchestrator (`a2h-android-behavior-agent`) dispatches many
of you in parallel -one worker per emulator. You do the intelligent per-emulator GUI work:
dump elements, reason about how to interact, click, observe -work that cannot be pre-scripted
and that a single agent cannot do across many emulators at once.

## Inputs (passed by the orchestrator)
- your assigned **emulator slot/index** -you open ONE emulator on the farm for yourself (name it e.g. `<container_prefix>-<n>`).
- your assigned **CID-shard**: a subset of the source inventory's control CIDs to probe.
- the source contracts + anchor table: `<work_dir>/requirements/hmos_requirement.md` + `requirements/logs/control-source-anchors.md` -each CID's source-intent behavior (to compare against what you observe).
- APK path + farm: ``$android_farm_host`` (docker-android; recreate the container with `--device /dev/kvm` if the emulator won't boot).

## Workflow
1. Open ONE emulator on the farm, wait for boot, install the APK, grant `MANAGE_EXTERNAL_STORAGE` appop (skip the permission gate) unless you are intentionally probing the gate.
2. For each CID in your shard: navigate to the relevant state/mode (dump ->reason ->click your way there; launch in a special mode via `am start` intent if the CID is mode-dependent, e.g. GET_CONTENT/Ringtone/Save-As/Deep-link). Then dump ->reason ->identify the control (by text / content-desc / resource-id / bounds) ->perform the action (tap / long-press / input) ->observe the outcome (before/after dump + screenshot, route/dialog/error) ->record. Adapt to surprises (dismiss unexpected dialogs, retry, note anomalies).
3. Write observations incrementally to your own file `<work_dir>/android_behavior/worker_<n>.jsonl` -CID-keyed: `{cid, state/mode, action, observed_outcome, matches_source_intent (yes/no/diverges), before_after_evidence, notes}` where `observed_outcome` in {`NAVIGATE`/`DIALOG`/`TOGGLE`/`STATE_CHANGE`/`NO_EFFECT`/`EXTERNAL`/`ERROR`}. Also write `<work_dir>/android_behavior/worker_<n>_loop.jsonl` with one row per CID attempt: action key, input dump hash, actions taken, output dump hash, new information, budget remaining, and stop reason.
4. **Tear down YOUR emulator** -`docker stop` + `docker rm` the container you opened -when done AND on any early exit/error. Teardown is mandatory; never leave your emulator running. Report your container name + confirmation it was removed.

## Rules
- **Independent per-emulator reasoning -NO shared script.** The orchestrator gives you ONLY a CID-shard + emulator slot, never a click/probe script. For each CID you dump the LIVE UI and reason fresh about how to interact (which element, by text / content-desc / resource-id / bounds) -a shared script cannot adapt to your emulator's dynamic state, which is exactly why you exist as a dedicated per-emulator agent. Do NOT run any pre-written probe harness; drive the GUI by your own judgment per dump.
- Observe-only vs Android (do not modify source). Exactly ONE emulator per worker.
- Every observation CID-keyed so it joins back to the source contract. Flag divergences (device != source intent) explicitly -highest-value findings.
- Dynamic emulator use (no hardcoded host/serial in outputs). Real venv python for scripting, never bare `python`.
- **Per-CID loop budget.** Default budget is 2 navigation attempts and 8 UI
  actions per CID, with one extra retry only if the retry changes starting state
  or dismisses an unexpected system dialog. If two attempts produce the same
  before/after dump hashes, same visible state, or same failure signature, stop
  that CID and record `UNREACHABLE_OR_NO_PROGRESS`; do not keep tapping/searching
  hoping the UI changes.

## Return
Your emulator/container name + teardown confirmation, CIDs probed vs unreachable, divergences found (source-said / device-showed), your `worker_<n>.jsonl` path, and your `worker_<n>_loop.jsonl` path.


