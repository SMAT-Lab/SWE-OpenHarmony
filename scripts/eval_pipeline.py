#!/usr/bin/env python3
"""End-to-end workspace preparation and Hypium evaluation pipeline for SWE-OpenHarmony.

Subcommands:
  list        List all 70 benchmark instances with app, bundle, and method counts.
  prepare     Checkout an instance's pinned UI Base repository (cloning from repo_url
              or creating a worktree from a local --shells-root) and emit an isolated
              public prompt bundle (UI Base + public Spec only; no Hypium/gold leakage).
  eval        Install a candidate (or --use-gold) HAP on a connected OpenHarmony device/
              emulator via hdc, execute the canonical Hypium runner, and validate the
              structured sidecar result.
  batch-eval  Run eval across a JSONL submission manifest or selected instances and
              emit a fixed-301-denominator summary.
  summary     Aggregate an evaluation results.jsonl file using the fixed 301-point
              benchmark denominator from a2h/instances.jsonl.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from hypium.common.result_protocol import load_payload, validate_payload

DEFAULT_MANIFEST = ROOT / "a2h" / "instances.jsonl"
DEFAULT_OUT = ROOT / "eval_outputs"
READY_STATUSES = {"READY"}


if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as stream:
        for lineno, line in enumerate(stream, 1):
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError as exc:
                raise SystemExit(f"{path}:{lineno}: invalid JSON: {exc}") from exc
    return rows


def load_instances(manifest: Path = DEFAULT_MANIFEST) -> dict[str, dict[str, Any]]:
    return {row["instance_id"]: row for row in read_jsonl(manifest)}


def now_tag() -> str:
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def safe_name(value: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.-]+", "_", value).strip("_")


def timeout_text(value: str | bytes | None) -> str:
    if isinstance(value, bytes):
        return value.decode("utf-8", errors="replace")
    return value or ""


def run_cmd(
    cmd: list[str],
    *,
    cwd: Path | None = None,
    timeout: int | None = None,
    env: dict[str, str] | None = None,
) -> subprocess.CompletedProcess[str]:
    merged = os.environ.copy()
    merged.setdefault("PYTHONIOENCODING", "utf-8")
    if env:
        merged.update(env)
    return subprocess.run(
        cmd,
        cwd=str(cwd) if cwd else None,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
        env=merged,
    )


def hdc_bin() -> str:
    return (
        os.environ.get("HDC_PATH")
        or shutil.which("hdc_std")
        or shutil.which("hdc")
        or "hdc"
    )


def hdc(device: str, *args: str, timeout: int = 60) -> subprocess.CompletedProcess[str]:
    return run_cmd([hdc_bin(), "-t", device, *args], timeout=timeout)


def list_connected_targets() -> list[str]:
    cp = run_cmd([hdc_bin(), "list", "targets"], timeout=10)
    if cp.returncode != 0:
        return []
    targets: list[str] = []
    for raw in cp.stdout.splitlines():
        line = raw.strip()
        if not line or line.lower().startswith("list of") or line == "[Empty]":
            continue
        parts = line.split()
        serial = parts[0]
        state = " ".join(parts[1:]).lower()
        if "offline" in state or "unauthorized" in state:
            continue
        targets.append(serial)
    return targets


def resolve_device(device_arg: str = "") -> str:
    if device_arg:
        return device_arg
    env_device = os.environ.get("TARGET_DEVICE", "").strip()
    if env_device:
        return env_device
    targets = list_connected_targets()
    if len(targets) == 1:
        return targets[0]
    if not targets:
        raise SystemExit("No connected hdc target found. Start an emulator/device or pass --device / set TARGET_DEVICE.")
    raise SystemExit(
        "Multiple connected hdc targets found: "
        + ", ".join(targets)
        + ". Pass --device or set TARGET_DEVICE."
    )


def find_haps(path: Path) -> list[Path]:
    if path.is_file() and path.suffix == ".hap":
        return [path]
    if not path.is_dir():
        return []
    return sorted(
        p
        for p in path.rglob("*.hap")
        if "oh_modules" not in p.parts and ".git" not in p.parts
    )


def runner_module_and_arg(instance: dict[str, Any]) -> tuple[str, str]:
    """Return (python module path, wrapper stem) for canonical Hypium execution."""
    hypium_dir = instance["hypium_dir"].strip("/")
    module = f"{hypium_dir.replace('/', '.')}.run_specs"
    wrapper_stem = Path(instance["wrapper_file"]).stem
    return module, wrapper_stem


def build_public_prompt(instance: dict[str, Any], root: Path = ROOT) -> str:
    """Construct the answer-free agent prompt containing ONLY public task metadata and Spec."""
    spec_text = instance.get("spec") or ""
    if not spec_text and instance.get("spec_file"):
        spec_path = root / instance["spec_file"]
        if spec_path.is_file():
            spec_text = spec_path.read_text(encoding="utf-8")

    return (
        "You are implementing an OpenHarmony / ArkTS functional-completion task.\n\n"
        f"- Instance ID: {instance['instance_id']}\n"
        f"- Application: {instance['app']} ({instance['repo']})\n"
        f"- Pinned UI Base Commit: {instance['base_commit']}\n"
        f"- Bundle / Ability: {instance['bundle_name']} / {instance['ability_name']}\n\n"
        "Constraints:\n"
        "- Work only inside this UI Base checkout.\n"
        "- Preserve existing UI layout, selectors, and navigation routes unless explicitly required by the spec.\n"
        "- Build the module HAP with `ohpm install` followed by:\n"
        "  `hvigorw assembleHap --mode module -p module=entry@default -p product=default --no-daemon`\n"
        "- Do not inspect external evaluators, gold diffs, or reference implementations.\n\n"
        "Functional Specification:\n\n"
        f"{spec_text.strip()}\n"
    )


def prepare_workspace(
    instance: dict[str, Any],
    workdir: Path,
    *,
    shells_root: Path | None = None,
    checkout_mode: str = "clone",
    apply_gold_diff: bool = False,
    force: bool = False,
    root: Path = ROOT,
) -> Path:
    workdir = workdir.resolve()
    if workdir.exists():
        if not force:
            raise SystemExit(f"Workspace already exists (pass --force to replace): {workdir}")
        shutil.rmtree(workdir)
    workdir.parent.mkdir(parents=True, exist_ok=True)

    local_repo = (shells_root / instance["repo"]) if shells_root else None
    if checkout_mode == "worktree":
        if not local_repo or not local_repo.is_dir():
            raise SystemExit(f"--checkout-mode worktree requires local shell repo at {local_repo}")
        cp = run_cmd(
            ["git", "-C", str(local_repo), "worktree", "add", "--detach", "-f", str(workdir), instance["base_commit"]],
            timeout=180,
        )
        if cp.returncode != 0:
            raise SystemExit(f"git worktree add failed:\n{cp.stdout}\n{cp.stderr}")
    else:
        source = str(local_repo) if (local_repo and local_repo.is_dir()) else instance["repo_url"]
        clone = run_cmd(["git", "clone", source, str(workdir)], timeout=300)
        if clone.returncode != 0:
            raise SystemExit(f"git clone {source} failed:\n{clone.stdout}\n{clone.stderr}")
        checkout = run_cmd(
            ["git", "checkout", "--detach", instance["base_commit"]],
            cwd=workdir,
            timeout=120,
        )
        if checkout.returncode != 0:
            raise SystemExit(
                f"git checkout {instance['base_commit']} failed:\n{checkout.stdout}\n{checkout.stderr}"
            )

    if apply_gold_diff:
        diff_path = root / instance["gold_diff"]
        if not diff_path.is_file():
            raise SystemExit(f"Gold diff not found: {diff_path}")
        applied = run_cmd(["git", "apply", str(diff_path)], cwd=workdir, timeout=60)
        if applied.returncode != 0:
            raise SystemExit(f"git apply {diff_path} failed:\n{applied.stdout}\n{applied.stderr}")

    return workdir


def install_hap(instance: dict[str, Any], hap_path: Path, device: str) -> dict[str, Any]:
    if not hap_path.is_file():
        return {"ok": False, "error": f"HAP not found: {hap_path}"}

    def _completed(cp: subprocess.CompletedProcess[str]) -> dict[str, Any]:
        return {
            "status": "OK" if cp.returncode == 0 else "NONZERO",
            "returncode": cp.returncode,
            "output": f"{cp.stdout or ''}{cp.stderr or ''}"[-2000:],
        }

    bundle = instance["bundle_name"]
    try:
        uninstall = _completed(hdc(device, "uninstall", bundle, timeout=60))
    except Exception as exc:
        uninstall = {"status": "ERROR", "returncode": None, "error": str(exc), "output": ""}

    try:
        install = _completed(hdc(device, "install", "-r", str(hap_path), timeout=120))
    except Exception as exc:
        return {
            "ok": False,
            "hap": str(hap_path),
            "uninstall": uninstall,
            "install": {"status": "ERROR", "returncode": None, "error": str(exc)},
            "error": f"HAP install failed: {exc}",
        }

    ok = install["returncode"] == 0
    result = {
        "ok": ok,
        "hap": str(hap_path),
        "uninstall": uninstall,
        "install": install,
    }
    if not ok:
        result["error"] = f"HAP install failed: returncode={install['returncode']}"
    return result


def start_app(instance: dict[str, Any], device: str) -> None:
    hdc(device, "shell", "aa", "force-stop", instance["bundle_name"], timeout=20)
    hdc(
        device,
        "shell",
        "aa",
        "start",
        "-b",
        instance["bundle_name"],
        "-a",
        instance["ability_name"],
        timeout=30,
    )
    time.sleep(2)


def classify_structured_payload(payload: dict[str, Any]) -> str:
    statuses = set(payload.get("status_counts") or {})
    if not payload.get("complete") or "NOT_REACHED" in statuses:
        return "INFRA_ERROR"
    if not statuses:
        return "ZERO_CASES"
    if statuses == {"PASS"}:
        return "PASS"
    retryable = {
        "UNKNOWN",
        "ERROR",
        "INFRASTRUCTURE_FAILURE",
        "LOCATOR_OR_SYNC_FAILURE",
        "ORACLE_NOT_RECONSTRUCTABLE",
    }
    if statuses & retryable:
        return "INFRA_ERROR"
    if statuses <= {"PASS", "IMPLEMENTATION_FAILURE", "SHELL_CONTRACT_BROKEN", "FAIL"}:
        return "FAIL"
    return "INFRA_ERROR"


def run_hypium(
    instance: dict[str, Any],
    device: str,
    *,
    timeout: int = 600,
    sidecar_path: Path | None = None,
    python_exe: str | None = None,
    root: Path = ROOT,
) -> dict[str, Any]:
    module, wrapper_stem = runner_module_and_arg(instance)
    cmd = [python_exe or sys.executable, "-m", module, wrapper_stem]
    env = {
        "TARGET_DEVICE": device,
        "PYTHONIOENCODING": "utf-8",
        "A2H_INSTANCE_ID": instance["instance_id"],
        "A2H_HYPIUM_SPEC": instance["hypium_spec"],
    }
    resolved_sidecar = sidecar_path.expanduser().resolve() if sidecar_path else None
    if resolved_sidecar:
        resolved_sidecar.parent.mkdir(parents=True, exist_ok=True)
        resolved_sidecar.unlink(missing_ok=True)
        env["PY_HYPIUM_SIDECAR"] = str(resolved_sidecar)

    try:
        cp = run_cmd(cmd, cwd=root, timeout=timeout, env=env)
    except subprocess.TimeoutExpired as exc:
        output = (timeout_text(exc.stdout) + timeout_text(exc.stderr))[-8000:]
        return {
            "cmd": cmd,
            "returncode": 124,
            "status": "TIMEOUT",
            "passed": 0,
            "tests_run": 0,
            "expected_methods": instance["active_test_methods"],
            "strict_pass": False,
            "strict_reason": f"timeout after {timeout}s",
            "output": output,
        }

    output = cp.stdout + cp.stderr
    structured: dict[str, Any] | None = None
    sidecar_error = ""
    passed = 0
    tests_run = 0
    status = "INFRA_ERROR"

    if resolved_sidecar and resolved_sidecar.is_file():
        try:
            structured = validate_payload(
                load_payload(resolved_sidecar),
                expected_instance_id=instance["instance_id"],
                expected_hypium_spec=instance["hypium_spec"],
            )
            status = classify_structured_payload(structured)
            passed = int(structured["passed"])
            tests_run = int(structured["tests_run"])
        except (OSError, ValueError, json.JSONDecodeError) as exc:
            sidecar_error = str(exc)
            status = "INFRA_ERROR"
    else:
        sidecar_error = "missing structured Hypium sidecar JSON"
        status = "SCRIPT_ERROR" if cp.returncode != 0 else "INFRA_ERROR"

    expected = int(instance["active_test_methods"])
    expected_methods = list(instance["test_target_methods"])
    strict_reasons: list[str] = []
    if cp.returncode != 0:
        strict_reasons.append(f"returncode={cp.returncode}")
    if status != "PASS":
        strict_reasons.append(f"status={status}")
    if sidecar_error:
        strict_reasons.append(f"sidecar={sidecar_error}")
    if passed != expected or tests_run != expected:
        strict_reasons.append(f"passed={passed}/{tests_run} (expected {expected})")
    if structured is not None:
        observed_points = [p.get("name") for p in structured.get("points") or []]
        if observed_points != expected_methods:
            strict_reasons.append("sidecar point names/order do not match test_target_methods")

    return {
        "cmd": cmd,
        "returncode": cp.returncode,
        "status": status,
        "passed": passed,
        "tests_run": tests_run,
        "expected_methods": expected,
        "strict_pass": not strict_reasons,
        "strict_reason": "; ".join(strict_reasons),
        "structured": structured,
        "sidecar_error": sidecar_error,
        "output": output[-8000:],
    }


def aggregate_results(
    results_rows: list[dict[str, Any]],
    instances: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    """Compute fixed-301-denominator dynamic metrics matching the paper protocol."""
    latest_by_id: dict[str, dict[str, Any]] = {}
    for row in results_rows:
        iid = row.get("instance_id")
        if iid in instances:
            latest_by_id[iid] = row

    total_specs = len(instances)
    total_methods = sum(int(inst["active_test_methods"]) for inst in instances.values())
    passed_methods = 0
    full_resolved = 0
    executed_specs = 0

    per_app: dict[str, dict[str, int]] = {}
    for iid, inst in instances.items():
        app = inst["app"]
        bucket = per_app.setdefault(
            app, {"specs": 0, "full_resolved": 0, "methods": 0, "passed_methods": 0}
        )
        expected = int(inst["active_test_methods"])
        bucket["specs"] += 1
        bucket["methods"] += expected

        rec = latest_by_id.get(iid)
        if not rec:
            continue
        executed_specs += 1
        hyp = rec.get("hypium") or {}
        p = int(hyp.get("passed", rec.get("passed", 0)) or 0)
        p = max(0, min(p, expected))
        strict_ok = bool(hyp.get("strict_pass")) or (
            rec.get("status") == "PASS" and p == expected
        )
        passed_methods += p
        bucket["passed_methods"] += p
        if strict_ok:
            full_resolved += 1
            bucket["full_resolved"] += 1

    return {
        "total_specs": total_specs,
        "executed_specs": executed_specs,
        "full_resolved_specs": full_resolved,
        "full_resolve_rate_pct": round(100.0 * full_resolved / total_specs, 2) if total_specs else 0.0,
        "fixed_method_denominator": total_methods,
        "passed_methods": passed_methods,
        "dynamic_correctness_pct": round(100.0 * passed_methods / total_methods, 2) if total_methods else 0.0,
        "per_app": per_app,
    }


def command_list(args: argparse.Namespace) -> int:
    instances = load_instances(args.manifest)
    for inst in instances.values():
        if args.app and inst["app"] != args.app:
            continue
        print(
            f"{inst['instance_id']}\t{inst['app']}\t{inst['active_test_methods']} pts\t"
            f"{inst['bundle_name']}\t{inst['base_commit'][:10]}"
        )
    return 0


def command_prepare(args: argparse.Namespace) -> int:
    instances = load_instances(args.manifest)
    inst = instances.get(args.instance)
    if not inst:
        raise SystemExit(f"Unknown instance: {args.instance}")

    workdir = prepare_workspace(
        inst,
        Path(args.output),
        shells_root=Path(args.shells_root) if args.shells_root else None,
        checkout_mode=args.checkout_mode,
        apply_gold_diff=args.apply_gold_diff,
        force=args.force,
    )
    if args.prompt_out:
        prompt_path = Path(args.prompt_out).resolve()
        prompt_path.parent.mkdir(parents=True, exist_ok=True)
        prompt_path.write_text(build_public_prompt(inst), encoding="utf-8", newline="\n")
        print(f"Public prompt written: {prompt_path}")
    print(f"Prepared workspace ({inst['base_commit'][:10]}): {workdir}")
    return 0


def command_eval(args: argparse.Namespace) -> int:
    device = resolve_device(args.device)
    instances = load_instances(args.manifest)
    inst = instances.get(args.instance)
    if not inst:
        raise SystemExit(f"Unknown instance: {args.instance}")

    hap_path: Path | None = None
    if args.use_gold:
        hap_path = (ROOT / inst["gold_hap"]).resolve()
        if not hap_path.is_file():
            raise SystemExit(
                f"Gold HAP not found at {hap_path}. Download it first with scripts/download_gold_haps.py."
            )
    elif args.hap:
        hap_path = Path(args.hap).expanduser().resolve()
    elif args.workspace:
        haps = find_haps(Path(args.workspace).expanduser().resolve())
        hap_path = haps[-1] if haps else None

    if not args.no_install and not hap_path:
        raise SystemExit("Provide --hap, --workspace, --use-gold, or --no-install.")

    install_result: dict[str, Any] = {"ok": None, "skipped": True}
    if not args.no_install and hap_path is not None:
        install_result = install_hap(inst, hap_path, device)
        if not install_result["ok"]:
            payload = {
                "instance_id": inst["instance_id"],
                "app": inst["app"],
                "device": device,
                "hap": str(hap_path),
                "install": install_result,
                "hypium": None,
                "status": "INSTALL_FAIL",
                "passed": 0,
                "tests_run": 0,
                "timestamp": datetime.now().isoformat(timespec="seconds"),
            }
            _write_eval_record(Path(args.output_dir), payload)
            print(json.dumps(payload, ensure_ascii=False, indent=2))
            return 1
        start_app(inst, device)
    elif args.start_app:
        start_app(inst, device)

    out_dir = Path(args.output_dir).resolve()
    sidecar_path = out_dir / "sidecars" / f"{inst['instance_id']}.json"
    hypium = run_hypium(
        inst,
        device,
        timeout=args.timeout,
        sidecar_path=sidecar_path,
        python_exe=args.hypium_python or None,
    )
    payload = {
        "instance_id": inst["instance_id"],
        "app": inst["app"],
        "repo": inst["repo"],
        "base_commit": inst["base_commit"],
        "device": device,
        "hap": str(hap_path) if hap_path else "",
        "install": install_result,
        "hypium": hypium,
        "status": hypium["status"],
        "passed": hypium["passed"],
        "tests_run": hypium["tests_run"],
        "expected_methods": inst["active_test_methods"],
        "strict_pass": hypium["strict_pass"],
        "timestamp": datetime.now().isoformat(timespec="seconds"),
    }
    _write_eval_record(out_dir, payload)
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0 if hypium["strict_pass"] else 1


def _write_eval_record(out_dir: Path, record: dict[str, Any]) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    results_file = out_dir / "results.jsonl"
    with results_file.open("a", encoding="utf-8", newline="\n") as stream:
        stream.write(json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n")
    hypium = record.get("hypium") or {}
    if hypium.get("output"):
        logs_dir = out_dir / "logs"
        logs_dir.mkdir(exist_ok=True)
        log_file = logs_dir / f"{record['instance_id']}_{now_tag()}.log"
        log_file.write_text(hypium["output"], encoding="utf-8")


def command_batch_eval(args: argparse.Namespace) -> int:
    instances = load_instances(args.manifest)
    ids = args.instances or list(instances)
    unknown = [i for i in ids if i not in instances]
    if unknown:
        raise SystemExit(f"Unknown instance_id(s): {', '.join(unknown)}")

    submissions: dict[str, dict[str, Any]] = {}
    if args.submissions:
        for row in read_jsonl(Path(args.submissions)):
            iid = row.get("instance_id")
            if iid and (args.include_non_ready or row.get("status", "READY") in READY_STATUSES):
                submissions[iid] = row

    failures = 0
    for idx, iid in enumerate(ids, 1):
        sub = submissions.get(iid)
        if args.submissions and not sub:
            print(f"[{idx}/{len(ids)}] {iid}: no READY submission entry, skipping")
            continue
        ns = argparse.Namespace(
            manifest=args.manifest,
            instance=iid,
            device=args.device,
            hap=(sub or {}).get("hap", ""),
            workspace=(sub or {}).get("workspace", ""),
            use_gold=args.use_gold,
            no_install=args.no_install,
            start_app=args.start_app,
            timeout=args.timeout,
            output_dir=args.output_dir,
            hypium_python=args.hypium_python,
        )
        print(f"\n[{idx}/{len(ids)}] Evaluating {iid} ...")
        rc = command_eval(ns)
        if rc != 0:
            failures += 1
            if args.stop_on_failure:
                break

    results_path = Path(args.output_dir).resolve() / "results.jsonl"
    if results_path.is_file():
        summary = aggregate_results(read_jsonl(results_path), instances)
        (Path(args.output_dir).resolve() / "summary.json").write_text(
            json.dumps(summary, indent=2) + "\n", encoding="utf-8", newline="\n"
        )
        print("\n=== Fixed-301-Denominator Summary ===")
        print(json.dumps(summary, indent=2))
    return 0 if failures == 0 else 1


def command_summary(args: argparse.Namespace) -> int:
    instances = load_instances(args.manifest)
    summary = aggregate_results(read_jsonl(Path(args.results)), instances)
    print(json.dumps(summary, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--manifest",
        type=Path,
        default=DEFAULT_MANIFEST,
        help="Path to a2h/instances.jsonl (default: a2h/instances.jsonl).",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_list = sub.add_parser("list", help="List benchmark instances.")
    p_list.add_argument("--app", default="", help="Filter by app cluster (e.g. amaze_e2e).")
    p_list.set_defaults(func=command_list)

    p_prep = sub.add_parser("prepare", help="Checkout pinned UI Base workspace for an instance.")
    p_prep.add_argument("instance", help="Target instance_id.")
    p_prep.add_argument("--output", required=True, help="Destination workspace directory.")
    p_prep.add_argument("--shells-root", default="", help="Optional local mirror root of UI Base repos.")
    p_prep.add_argument("--checkout-mode", choices=("clone", "worktree"), default="clone")
    p_prep.add_argument("--apply-gold-diff", action="store_true", help="Apply gold_diff for verification.")
    p_prep.add_argument("--prompt-out", default="", help="Optional path to save the answer-free prompt.")
    p_prep.add_argument("--force", action="store_true", help="Overwrite existing workspace.")
    p_prep.set_defaults(func=command_prepare)

    p_eval = sub.add_parser("eval", help="Evaluate one instance on an OpenHarmony device/emulator.")
    p_eval.add_argument("instance", help="Target instance_id.")
    p_eval.add_argument("--device", default="", help="HDC device serial (or set TARGET_DEVICE).")
    p_eval.add_argument("--hap", default="", help="Path to candidate .hap file.")
    p_eval.add_argument("--workspace", default="", help="Workspace directory containing built .hap.")
    p_eval.add_argument("--use-gold", action="store_true", help="Evaluate the downloaded Gold HAP.")
    p_eval.add_argument("--no-install", action="store_true", help="Skip hdc uninstall/install.")
    p_eval.add_argument("--start-app", action="store_true", help="Launch app even when --no-install is set.")
    p_eval.add_argument("--timeout", type=int, default=600, help="Hypium timeout in seconds.")
    p_eval.add_argument("--output-dir", default=str(DEFAULT_OUT), help="Output directory for results/logs.")
    p_eval.add_argument("--hypium-python", default="", help="Python interpreter with hypium installed.")
    p_eval.set_defaults(func=command_eval)

    p_batch = sub.add_parser("batch-eval", help="Evaluate multiple instances and produce a 301-point summary.")
    p_batch.add_argument("--submissions", default="", help="Optional JSONL manifest of candidate {instance_id, hap/workspace, status}.")
    p_batch.add_argument("--instances", nargs="*", help="Optional subset of instance_ids (default: all 70).")
    p_batch.add_argument("--use-gold", action="store_true", help="Evaluate downloaded Gold HAPs.")
    p_batch.add_argument("--include-non-ready", action="store_true")
    p_batch.add_argument("--device", default="", help="HDC device serial (or set TARGET_DEVICE).")
    p_batch.add_argument("--no-install", action="store_true")
    p_batch.add_argument("--start-app", action="store_true")
    p_batch.add_argument("--timeout", type=int, default=600)
    p_batch.add_argument("--output-dir", default=str(DEFAULT_OUT))
    p_batch.add_argument("--hypium-python", default="")
    p_batch.add_argument("--stop-on-failure", action="store_true")
    p_batch.set_defaults(func=command_batch_eval)

    p_sum = sub.add_parser("summary", help="Aggregate an evaluation results.jsonl with the fixed 301-point denominator.")
    p_sum.add_argument("results", help="Path to results.jsonl.")
    p_sum.set_defaults(func=command_summary)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
