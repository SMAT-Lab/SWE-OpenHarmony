#!/usr/bin/env python3
"""
Run Phase 2 visual-judge cases through Codex CLI in a bounded worker pool.

This is the stable bridge used by both Claude Code and Codex pipeline agents:
agents prepare deterministic artifacts and a case manifest, then this script
invokes `codex exec` with screenshot images attached. The judging model remains
Codex/gpt-5.5 even when the orchestrating agent is Claude Code.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple


REQUIRED_OUTPUT_KEYS = [
    "state",
    "verdict",
    "structural_match",
    "visual_match",
    "reachability_match",
    "triage_bucket",
    "evidence_used",
    "evidence_gaps",
    "difference_inventory",
    "blocking_differences",
    "repair_guidance",
    "capture_or_context_defects",
    "accepted_minor_drift",
    "interaction_risks",
    "should_pass_phase2",
]

PATH_FIELDS = [
    "android_screenshot",
    "harmony_screenshot",
    "side_by_side",
    "android_view_tree",
    "harmony_view_tree",
    "structure_diff",
    "text_diff",
    "resource_diff",
    "geometry_diff",
    "reference_xml_gate",
    "visual_metric_prefilter",
    "visual_rerun_plan",
    "control_inventory_alignment",
    "reachability_probe",
]

LIST_PATH_FIELDS = [
    "code_or_resource_paths",
    "resource_mapping_paths",
    "extra_context_paths",
]

# Additive compatibility only: legacy Android keys and PATH_FIELDS above are
# intentionally unchanged.  I2H manifests may use the neutral aliases, while
# downstream prompts continue to receive every established A2H field/path.
SOURCE_PATH_ALIASES = {
    "source_screenshot": "android_screenshot",
    "source_view_tree": "android_view_tree",
}


def apply_source_aliases(case: Dict[str, Any]) -> Dict[str, Any]:
    compatible = dict(case)
    for source_field, android_field in SOURCE_PATH_ALIASES.items():
        if source_field in compatible and android_field not in compatible:
            compatible[android_field] = compatible[source_field]
        elif android_field in compatible and source_field not in compatible:
            compatible[source_field] = compatible[android_field]
    if "source_platform" not in compatible:
        compatible["source_platform"] = "android"
    return compatible


def load_manifest(path: Path) -> List[Dict[str, Any]]:
    text = path.read_text(encoding="utf-8-sig")
    if not text.strip():
        return []
    if path.suffix.lower() == ".jsonl":
        return [apply_source_aliases(json.loads(line)) for line in text.splitlines() if line.strip()]
    data = json.loads(text)
    if isinstance(data, list):
        return [apply_source_aliases(case) for case in data]
    if isinstance(data, dict) and isinstance(data.get("cases"), list):
        return [apply_source_aliases(case) for case in data["cases"]]
    if isinstance(data, dict):
        return [apply_source_aliases(data)]
    raise ValueError(f"Unsupported manifest shape: {path}")


def resolve_path(value: Any, base: Path) -> Optional[Path]:
    if not value:
        return None
    p = Path(str(value))
    if not p.is_absolute():
        p = base / p
    return p


def safe_state_id(case: Dict[str, Any], index: int) -> str:
    raw = str(case.get("state_id") or case.get("state") or f"case_{index:04d}")
    safe = re.sub(r"[^A-Za-z0-9_.-]+", "_", raw).strip("._")
    return safe or f"case_{index:04d}"


def validate_unique_state_ids(cases: List[Dict[str, Any]]) -> None:
    seen: Dict[str, int] = {}
    for index, case in enumerate(cases, start=1):
        state_id = safe_state_id(case, index)
        if state_id in seen:
            raise ValueError(
                f"visual state ID collision after normalization: cases {seen[state_id]} and {index}: {state_id}"
            )
        seen[state_id] = index


def read_excerpt(path: Path, limit: int) -> str:
    try:
        data = path.read_text(encoding="utf-8", errors="replace")
    except Exception as exc:
        return f"[READ_ERROR] {exc}"
    if len(data) <= limit:
        return data
    return data[:limit] + f"\n\n[TRUNCATED after {limit} chars from {path}]"


def iter_context_paths(case: Dict[str, Any], base: Path) -> Iterable[Tuple[str, Path]]:
    for field in PATH_FIELDS:
        p = resolve_path(case.get(field), base)
        if p:
            yield field, p
    for field in LIST_PATH_FIELDS:
        for item in case.get(field) or []:
            p = resolve_path(item, base)
            if p:
                yield field, p


def image_paths(case: Dict[str, Any], base: Path) -> List[Path]:
    images: List[Path] = []
    for field in ["source_screenshot", "android_screenshot", "harmony_screenshot"]:
        p = resolve_path(case.get(field), base)
        if p and p.exists() and p.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}:
            images.append(p)
    deduped: List[Path] = []
    seen = set()
    for p in images:
        key = str(p.resolve()).lower()
        if key not in seen:
            seen.add(key)
            deduped.append(p)
    return deduped


def build_prompt(
    case: Dict[str, Any],
    state_id: str,
    contract_text: str,
    base: Path,
    max_file_chars: int,
) -> str:
    lines: List[str] = []
    lines.append("You are running as the external Codex/gpt-5.5 visual judge for A2H Phase 2.")
    lines.append("Return only the required text schema. Do not edit files or run tools.")
    lines.append("")
    lines.append("## Visual Judge Contract")
    lines.append(contract_text)
    lines.append("")
    lines.append("## Case")
    lines.append(f"state_id: {state_id}")
    for key, value in case.items():
        if key not in {"state_id", "state"}:
            lines.append(f"{key}: {value}")
    lines.append("")
    lines.append("## Attached Images")
    imgs = image_paths(case, base)
    if imgs:
        for img in imgs:
            lines.append(f"- {img}")
    else:
        lines.append("- none; report this as context_gap unless screenshot paths are readable in text context")
    lines.append("")
    lines.append("## Text Context Artifacts")
    for field, path in iter_context_paths(case, base):
        if path.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}:
            continue
        lines.append(f"\n### {field}: {path}")
        if path.exists():
            lines.append(read_excerpt(path, max_file_chars))
        else:
            lines.append("[MISSING]")
    lines.append("")
    lines.append("Now judge this state. Output exactly the schema from the contract.")
    return "\n".join(lines)


def validate_output(text: str, state_id: str, *, has_images: bool = True) -> Tuple[bool, List[str]]:
    errors: List[str] = []
    for key in REQUIRED_OUTPUT_KEYS:
        if not re.search(rf"(?m)^{re.escape(key)}\s*:", text):
            errors.append(f"missing key: {key}")
    for key in REQUIRED_OUTPUT_KEYS:
        match = re.search(rf"(?m)^{re.escape(key)}[ \t]*:[ \t]*([^\r\n]*)$", text)
        if match and not match.group(1).strip():
            errors.append(f"empty value: {key}")
    verdict = re.search(r"(?m)^verdict\s*:\s*(PASS|FAIL)\s*$", text)
    if not verdict:
        errors.append("missing or invalid verdict")
    enums = {
        "structural_match": {"PASS", "FAIL"},
        "visual_match": {"PASS", "FAIL"},
        "reachability_match": {"PASS", "FAIL"},
        "triage_bucket": {"PASS", "blocking_major", "actionable", "context_gap"},
        "should_pass_phase2": {"true", "false"},
    }
    values: Dict[str, str] = {}
    for key, allowed in enums.items():
        match = re.search(rf"(?m)^{re.escape(key)}\s*:\s*([^\r\n]+?)\s*$", text)
        if match:
            values[key] = match.group(1).strip()
            if values[key] not in allowed:
                errors.append(f"invalid enum: {key}")
    blocking = re.search(r"(?m)^blocking_differences\s*:\s*([^\r\n]+?)\s*$", text)
    blocking_value = blocking.group(1).strip().lower() if blocking else ""
    no_blocking = blocking_value in {"none", "[]", "n/a"}
    if verdict:
        if verdict.group(1) == "PASS":
            if values.get("should_pass_phase2") != "true":
                errors.append("PASS requires should_pass_phase2: true")
            if any(values.get(key) != "PASS" for key in
                   ("structural_match", "visual_match", "reachability_match")):
                errors.append("PASS requires all match dimensions PASS")
            if values.get("triage_bucket") != "PASS" or not no_blocking:
                errors.append("PASS cannot contain blocking differences")
        else:
            if values.get("should_pass_phase2") != "false":
                errors.append("FAIL requires should_pass_phase2: false")
            if values.get("triage_bucket") not in {"blocking_major", "actionable", "context_gap"}:
                errors.append("FAIL requires a blocking/actionable triage bucket")
            if no_blocking:
                errors.append("FAIL requires actionable blocking differences")
    if re.search(r"```|^\s*{", text, re.M):
        errors.append("contains fenced markdown or JSON-like output")
    if not re.search(rf"(?m)^state\s*:\s*{re.escape(state_id)}\s*$", text):
        errors.append("state line does not match state_id")
    if verdict and verdict.group(1) == "PASS" and not has_images:
        errors.append("PASS is forbidden without at least one readable image")
    return not errors, errors


def run_one(
    case: Dict[str, Any],
    index: int,
    args: argparse.Namespace,
    contract_text: str,
) -> Dict[str, Any]:
    base = Path(args.work_dir).resolve()
    out_dir = Path(args.out_dir).resolve()
    state_id = safe_state_id(case, index)
    state_dir = out_dir / state_id
    state_dir.mkdir(parents=True, exist_ok=True)

    final_path = state_dir / "final.txt"
    stderr_path = state_dir / "stderr.txt"
    prompt_path = state_dir / "prompt.txt"
    meta_path = state_dir / "meta.json"

    images = image_paths(case, base)
    source = resolve_path(case.get("source_screenshot") or case.get("android_screenshot"), base)
    target = resolve_path(case.get("harmony_screenshot"), base)
    if source is None or target is None or source not in images or target not in images:
        raise ValueError("visual case requires readable source and target images")
    prompt = build_prompt(case, state_id, contract_text, base, args.max_file_chars)
    if args.keep_prompts:
        prompt_path.write_text(prompt, encoding="utf-8")

    cmd = [
        args.codex_bin,
        "exec",
        "--skip-git-repo-check",
        "--ephemeral",
        "--sandbox",
        "read-only",
        "-m",
        args.model,
        "-C",
        str(base),
        "-o",
        str(final_path),
    ]
    if args.json_events:
        cmd.append("--json")
    for img in image_paths(case, base):
        cmd.extend(["--image", str(img)])
    cmd.append("-")

    started = time.time()
    attempts: List[Dict[str, Any]] = []
    final_text = ""
    valid = False
    validation_errors: List[str] = []
    proc: subprocess.CompletedProcess[str]
    # The contract permits exactly one retry, and only for invalid judge output.
    # A process failure is not disguised as a schema retry.
    for attempt in range(1, 3):
        attempt_prompt = prompt
        if attempt == 2:
            attempt_prompt += (
                "\n\nYour previous output was invalid. Return the exact required schema once; "
                "fill every field and include actionable blocking evidence for FAIL."
            )
        proc = subprocess.run(
            cmd,
            input=attempt_prompt,
            text=True,
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            timeout=args.timeout_seconds,
        )
        final_text = final_path.read_text(encoding="utf-8", errors="replace") if final_path.exists() else ""
        valid, validation_errors = validate_output(final_text, state_id, has_images=True)
        attempts.append({"attempt": attempt, "returncode": proc.returncode,
                         "validation_errors": list(validation_errors)})
        if proc.returncode != 0 or valid:
            break
    duration = time.time() - started
    stderr_path.write_text(proc.stderr or "", encoding="utf-8")
    if proc.stdout:
        (state_dir / "stdout.txt").write_text(proc.stdout, encoding="utf-8")

    status = "PASS" if proc.returncode == 0 and valid else "INVALID"
    verdict_match = re.search(r"(?m)^verdict\s*:\s*(PASS|FAIL)\s*$", final_text)
    verdict = verdict_match.group(1) if verdict_match else "UNKNOWN"

    meta = {
        "state_id": state_id,
        "status": status,
        "verdict": verdict,
        "returncode": proc.returncode,
        "duration_seconds": round(duration, 3),
        "validation_errors": validation_errors,
        "attempt_count": len(attempts),
        "attempts": attempts,
        "final_path": str(final_path),
        "stderr_path": str(stderr_path),
        "images": [str(p) for p in image_paths(case, base)],
        "cmd": cmd[:-1] + ["<stdin>"],
    }
    meta_path.write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    return meta


def default_contract_path() -> Path:
    here = Path(__file__).resolve()
    return here.parent.parent / "references" / "phase-agents" / "a2h-visual-judge-agent.md"


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", required=True, help="JSON/JSONL case manifest")
    parser.add_argument("--work-dir", required=True, help="Run work directory; relative paths resolve here")
    parser.add_argument("--out-dir", required=True, help="Output directory for per-state reports")
    parser.add_argument("--contract", default=str(default_contract_path()), help="Visual judge contract markdown")
    parser.add_argument("--model", default=os.environ.get("A2H_VISUAL_JUDGE_MODEL", "gpt-5.5"))
    parser.add_argument("--codex-bin", default=os.environ.get("CODEX_BIN") or shutil.which("codex") or shutil.which("codex.cmd") or "codex")
    parser.add_argument("--jobs", type=int, default=int(os.environ.get("A2H_VISUAL_JUDGE_JOBS", "16")))
    parser.add_argument("--timeout-seconds", type=int, default=int(os.environ.get("A2H_VISUAL_JUDGE_TIMEOUT", "600")))
    parser.add_argument("--max-file-chars", type=int, default=20000)
    parser.add_argument("--keep-prompts", action="store_true")
    parser.add_argument("--json-events", action="store_true", help="Keep Codex JSONL event stream in stdout.txt")
    args = parser.parse_args(argv)

    work_dir = Path(args.work_dir).resolve()
    manifest_path = Path(args.manifest).resolve()
    requested_out = Path(args.out_dir)
    if requested_out.is_absolute():
        raise SystemExit("--out-dir must be relative to --work-dir")
    out_dir = (work_dir / requested_out).resolve()
    try:
        out_dir.relative_to(work_dir)
    except ValueError as exc:
        raise SystemExit("--out-dir must stay under --work-dir") from exc
    args.out_dir = str(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    contract_text = Path(args.contract).read_text(encoding="utf-8", errors="replace")
    cases = load_manifest(manifest_path)
    if not cases:
        raise SystemExit("No visual judge cases found")
    validate_unique_state_ids(cases)

    jobs = max(1, min(args.jobs, len(cases)))
    results: List[Dict[str, Any]] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=jobs) as pool:
        futures = {
            pool.submit(run_one, case, i, args, contract_text): safe_state_id(case, i)
            for i, case in enumerate(cases, start=1)
        }
        for fut in concurrent.futures.as_completed(futures):
            state_id = futures[fut]
            try:
                result = fut.result()
            except Exception as exc:
                result = {"state_id": state_id, "status": "INVALID", "verdict": "UNKNOWN",
                          "error": str(exc)}
            results.append(result)
            print(json.dumps(result, ensure_ascii=False), flush=True)

    results.sort(key=lambda item: item.get("state_id", ""))
    summary = {
        "manifest": str(manifest_path),
        "model": args.model,
        "jobs": jobs,
        "total": len(results),
        "valid": sum(1 for r in results if r.get("status") == "PASS"),
        "invalid": sum(1 for r in results if r.get("status") != "PASS"),
        "verdict_pass": sum(1 for r in results if r.get("verdict") == "PASS"),
        "verdict_fail": sum(1 for r in results if r.get("verdict") == "FAIL"),
        "results": results,
    }
    if summary["total"] != len(cases) or len(summary["results"]) != len(cases):
        raise RuntimeError("visual summary must contain exactly one result per input case")
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    return 0 if summary["invalid"] == 0 else 2


if __name__ == "__main__":
    raise SystemExit(main())
