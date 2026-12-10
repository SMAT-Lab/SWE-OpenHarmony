#!/usr/bin/env python3
"""Fail-closed Phase 2 gate evaluator and deterministic checkpoint finalizer."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any, Mapping


class GateError(ValueError):
    pass


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def load_artifact(ref: Mapping[str, Any], work_dir: Path, label: str) -> tuple[Path, dict[str, Any]]:
    raw_path = ref.get("path")
    expected_hash = ref.get("sha256")
    if not isinstance(raw_path, str) or not raw_path or not isinstance(expected_hash, str) or len(expected_hash) != 64:
        raise GateError(f"{label} requires path and sha256")
    path = (work_dir / raw_path).resolve() if not Path(raw_path).is_absolute() else Path(raw_path).resolve()
    try:
        path.relative_to(work_dir.resolve())
    except ValueError as exc:
        raise GateError(f"{label} must stay under work_dir") from exc
    if not path.is_file() or sha256_file(path) != expected_hash.lower():
        raise GateError(f"{label} missing or hash mismatch")
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(data, dict):
        raise GateError(f"{label} must be a JSON object")
    return path, data


def require_final_visual_sampling(data: Mapping[str, Any]) -> None:
    states = data.get("states")
    if not isinstance(states, list) or not states:
        raise GateError("visual gate requires nonempty states")
    seen: set[str] = set()
    for state in states:
        if not isinstance(state, dict) or not isinstance(state.get("state_id"), str) or not state["state_id"]:
            raise GateError("visual state is malformed")
        state_id = state["state_id"]
        if state_id in seen:
            raise GateError(f"duplicate visual state: {state_id}")
        seen.add(state_id)
        verdict = state.get("verdict")
        must_sample = state.get("selected_for_final_sampling") is True or state.get("deferred") is True
        if must_sample:
            if (verdict != "PASS" or state.get("final_sampling") is not True
                    or state.get("cache_used") is True or state.get("cache_valid") is True):
                raise GateError(f"state {state_id} lacks uncached final sampling PASS")
        elif verdict != "PASS" or state.get("cache_valid") is not True:
            raise GateError(f"state {state_id} lacks PASS or cache-valid prior PASS")


def finalize_phase2(request: Mapping[str, Any], work_dir: Path) -> dict[str, Any]:
    if request.get("phase") != 2 or request.get("current_input_identity") in (None, ""):
        raise GateError("phase and current_input_identity are required")
    refs = request.get("artifacts")
    if not isinstance(refs, dict):
        raise GateError("artifact refs are required")

    required = {"visual_gate", "review", "resource_audit", "ui_freeze"}
    if set(refs) != required:
        raise GateError(f"artifact refs must be exactly {sorted(required)}")
    loaded = {name: load_artifact(refs[name], work_dir, name) for name in sorted(required)}
    visual = loaded["visual_gate"][1]
    review = loaded["review"][1]
    resource = loaded["resource_audit"][1]
    freeze = loaded["ui_freeze"][1]

    current_identity = request["current_input_identity"]
    for label, (_path, artifact) in loaded.items():
        if artifact.get("input_identity") != current_identity:
            raise GateError(f"{label} current input identity mismatch")

    require_final_visual_sampling(visual)
    if review.get("reviewer") != "a2h-test-reviewer" or review.get("independent") is not True or review.get("verdict") != "PASS":
        raise GateError("independent a2h-test-reviewer PASS is required")
    if review.get("review_stage") != "phase2" or review.get("dispatch_id") in (None, ""):
        raise GateError("independent Phase 2 reviewer dispatch evidence is required")
    if resource.get("resource_gate") != "PASS" or resource.get("launcher_icon_wired") != "PASS":
        raise GateError("resource_gate and launcher_icon_wired must both equal PASS")
    if freeze.get("status") != "FROZEN":
        raise GateError("freeze status/current input identity mismatch")

    bindings = {name: {"path": str(path), "sha256": refs[name]["sha256"].lower()}
                for name, (path, _data) in loaded.items()}
    checkpoint_core = {
        "phase": 2,
        "status": "PASS",
        "current_input_identity": current_identity,
        "artifacts": bindings,
        "review_dispatch_id": review["dispatch_id"],
        "review_verdict": "PASS",
        "freeze_status": "FROZEN",
    }
    checkpoint_hash = hashlib.sha256(json.dumps(checkpoint_core, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    checkpoint = {**checkpoint_core, "checkpoint_sha256": checkpoint_hash}
    return {
        "checkpoint": checkpoint,
        "manifest_projection": {
            "phase2_status": "PASS",
            "phase2_checkpoint_sha256": checkpoint_hash,
            "phase2_input_identity": request["current_input_identity"],
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--request", required=True)
    parser.add_argument("--work-dir", required=True)
    parser.add_argument("--checkpoint", required=True)
    parser.add_argument("--manifest-projection", required=True)
    args = parser.parse_args()
    work_dir = Path(args.work_dir).resolve()
    result = finalize_phase2(json.loads(Path(args.request).read_text(encoding="utf-8-sig")), work_dir)
    # Validation completes before either PASS projection is written. Keep both
    # outputs under work_dir and publish each through an atomic replacement.
    for label, raw_path, payload in (
        ("checkpoint", args.checkpoint, result["checkpoint"]),
        ("manifest projection", args.manifest_projection, result["manifest_projection"]),
    ):
        path = Path(raw_path).resolve()
        try:
            path.relative_to(work_dir)
        except ValueError as exc:
            raise GateError(f"{label} must stay under work_dir") from exc
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = path.with_name(path.name + ".tmp")
        temporary.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        temporary.replace(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
