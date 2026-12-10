# HomeTrans Cross-Ecosystem Task-Construction Workflow

This directory contains the source-oriented **HomeTrans** workflow used to construct SWE-OpenHarmony tasks from Android donor applications, as described in Section 3 of the paper (*Cross-Ecosystem Task Construction*).

## Contents

- `plugin.json`: Plugin manifest for the A2H end-to-end construction workflow.
- `PIPELINE_INVENTORY.json`: File inventory of the packaged construction pipeline.
- `hmos-a2h-end-to-end/`:
  - Phase dispatcher (`skills/hmos-a2h-end-to-end/SKILL.md`)
  - Phase contracts and agent specifications (Phase 0 setup, Phase 1 source-grounded requirements & atomic test cases, Phase 2 UI alignment & freeze, Phase 3 business implementation, verification, and feature excision)
  - Deterministic helper scripts and templates

## Scope Note

HomeTrans is an LLM-assisted, human-audited **benchmark construction workflow** separate from the coding-agent evaluation harness (`scripts/eval_pipeline.py`). Evaluated coding agents do not receive the HomeTrans pipeline or donor source artifacts.
