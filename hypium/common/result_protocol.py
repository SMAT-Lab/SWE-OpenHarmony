# -*- coding: utf-8 -*-
"""Versioned, timeout-safe structured results for portable Hypium runners."""

from __future__ import annotations

import json
import os
from collections import Counter
from pathlib import Path
from typing import Any

PROTOCOL = "PY_HYPIUM_SIDECAR_STRUCTURED_V1"
PROTOCOL_VERSION = 1
RUNNING = "RUNNING"
PASS = "PASS"
NOT_REACHED = "NOT_REACHED"
UNKNOWN = "UNKNOWN"
IMPLEMENTATION_FAILURE = "IMPLEMENTATION_FAILURE"
STRUCTURED_POINT_STATUSES = {
    PASS, NOT_REACHED, UNKNOWN, "SKIPPED", "EXPECTED_FAILURE",
    "UNEXPECTED_SUCCESS", "FAIL", "ERROR", "SHELL_CONTRACT_BROKEN",
    "LOCATOR_OR_SYNC_FAILURE", "INFRASTRUCTURE_FAILURE",
    "ORACLE_NOT_RECONSTRUCTABLE", IMPLEMENTATION_FAILURE,
}


def default_sidecar_path() -> Path:
    configured = os.environ.get("PY_HYPIUM_SIDECAR", "").strip()
    if configured:
        return Path(configured).expanduser().resolve()
    return Path(__file__).resolve().parents[2] / "last_test_result.json"


def identity_envelope() -> dict[str, Any] | None:
    configured = os.environ.get("A2H_IDENTITY_ENVELOPE", "").strip()
    if not configured:
        return None
    path = Path(configured).expanduser().resolve()
    value = json.loads(path.read_text(encoding="utf-8"))
    required = {
        "schema_version": int,
        "packet_path": str,
        "packet_sha256": str,
        "track": str,
        "commit": str,
        "tree_oid": str,
        "parent_commit": str,
        "artifact_path": str,
        "artifact_sha256": str,
        "target_device": str,
        "allocation_owner": str,
    }
    if not isinstance(value, dict) or any(
        not isinstance(value.get(key), expected) or value.get(key) in ("", 0)
        for key, expected in required.items()
    ):
        raise ValueError("identity envelope is missing required populated fields")
    if value["schema_version"] != 1 or value["track"] not in {"gold", "base"}:
        raise ValueError("identity envelope schema_version or track is invalid")
    for key, length in (("packet_sha256", 64), ("commit", 40), ("tree_oid", 40),
                        ("parent_commit", 40), ("artifact_sha256", 64)):
        item = value[key]
        if len(item) != length or any(char not in "0123456789abcdef" for char in item):
            raise ValueError(f"identity envelope {key} is not lowercase hexadecimal")
    return value


def canonical_method(module_name: str, class_name: str, method_name: str) -> str:
    return ".".join(str(part).strip() for part in (module_name, class_name, method_name) if str(part).strip())


def point_metadata(suite_name: str, module_name: str, class_name: str, method_name: str, *, index: int) -> dict[str, Any]:
    return {
        "index": index, "suite": suite_name, "module": str(module_name),
        "class": str(class_name), "test": str(method_name),
        "method": canonical_method(module_name, class_name, method_name),
    }


def point_record(metadata: dict[str, Any], *, status: str = NOT_REACHED) -> dict[str, Any]:
    return {**metadata, "status": status, "duration_ms": None}


def executed_results(results: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [point for point in results if str(point.get("status") or NOT_REACHED) != NOT_REACHED]


def summarize_results(results: list[dict[str, Any]]) -> dict[str, Any]:
    executed = executed_results(results)
    failures = [point for point in executed if point.get("status") != PASS]
    explicit_pass = sum(point.get("status") == PASS for point in executed)
    return {
        # Stable ordinary-consumer contract. `pass` is always counted from
        # explicit point PASS records, never inferred from failures.
        "sum": len(results),
        "pass": explicit_pass,
        "tests_run": len(results),
        "passed": explicit_pass,
        "executed_count": len(executed),
        "failed": len(failures),
        "failed_names": [str(point.get("method") or "<unknown>") for point in failures],
    }


def summarize_suites(suites: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [{"spec_id": str(suite.get("module") or "<unknown>"), **summarize_results(list(suite.get("results") or []))} for suite in suites]


def aggregate_run_status(results: list[dict[str, Any]], *, complete: bool, explicit_status: str = "") -> str:
    if explicit_status and explicit_status != RUNNING:
        return explicit_status
    if not complete:
        return RUNNING
    nonpassing = {str(point.get("status") or UNKNOWN) for point in results if point.get("status") != PASS}
    if not nonpassing:
        return PASS if results else "INFRASTRUCTURE_FAILURE"
    return next(iter(nonpassing)) if len(nonpassing) == 1 else "FAIL"


def build_payload(suites: list[dict[str, Any]], *, complete: bool = False, run_status: str = RUNNING, error: str = "") -> dict[str, Any]:
    points = [point for suite in suites for point in list(suite.get("results") or [])]
    summary = summarize_results(points)
    payload = {
        "protocol": PROTOCOL,
        "protocol_version": PROTOCOL_VERSION,
        "instance_id": os.environ.get("A2H_INSTANCE_ID", ""),
        "hypium_spec": os.environ.get("A2H_HYPIUM_SPEC", ""),
        "complete": bool(complete),
        "run_status": aggregate_run_status(points, complete=bool(complete), explicit_status=run_status),
        "declared_count": len(points),
        **summary,
        "status_counts": dict(sorted(Counter(str(point.get("status") or UNKNOWN) for point in points).items())),
        "specs": summarize_suites(suites),
        "points": points,
        "suites": suites,
    }
    identity = identity_envelope()
    if identity is not None:
        payload["identity"] = identity
    if error:
        payload["error"] = str(error)
    return payload


class SidecarWriter:
    """Atomically persist initial, incremental, and final runner state."""

    def __init__(self, suite_targets: list[dict[str, Any]], sidecar_path: Path | None = None):
        self.path = (sidecar_path or default_sidecar_path()).resolve()
        self._result_index: dict[str, dict[str, Any]] = {}
        suites: list[dict[str, Any]] = []
        next_index = 0
        for suite_target in suite_targets:
            suite_name = str(suite_target["module"])
            results = []
            for target in suite_target.get("targets", []):
                record = point_record(point_metadata(suite_name, str(target["module"]), str(target["class"]), str(target["test"]), index=next_index))
                if not record["method"] or record["method"] in self._result_index:
                    raise ValueError(f"duplicate or empty canonical method: {record['method']!r}")
                self._result_index[record["method"]] = record
                results.append(record)
                next_index += 1
            suites.append({"module": suite_name, "results": results})
        self._suites = suites
        self.payload = build_payload(self._suites)
        self._write()

    def _write(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.path.with_name(f".{self.path.name}.{os.getpid()}.tmp")
        temporary.write_text(json.dumps(self.payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
        os.replace(temporary, self.path)

    def _refresh(self, *, complete: bool = False, run_status: str = RUNNING, error: str = "") -> None:
        self.payload = build_payload(self._suites, complete=complete, run_status=run_status, error=error)
        self._write()

    def record_result(self, method: str, status: str, *, duration_ms: int | None, error: str = "") -> None:
        if status not in STRUCTURED_POINT_STATUSES:
            raise ValueError(f"invalid structured point status: {status}")
        record = self._result_index.get(method)
        if record is None:
            raise KeyError(f"unknown canonical method: {method}")
        if record["status"] != NOT_REACHED:
            raise ValueError(f"duplicate result for canonical method: {method}")
        record.update(status=status, duration_ms=None if duration_ms is None else int(duration_ms))
        if error:
            record["error"] = str(error)
        self._refresh()

    def finalize(self, *, run_status: str = "", error: str = "") -> None:
        complete = bool(self._result_index) and all(point["status"] != NOT_REACHED for point in self._result_index.values())
        self._refresh(complete=complete, run_status=run_status or RUNNING, error=error)

    def fail_before_run(self, message: str, *, run_status: str = "INFRASTRUCTURE_FAILURE") -> None:
        self._refresh(complete=False, run_status=run_status, error=message)


def validate_payload(
    payload: dict[str, Any],
    *,
    expected_instance_id: str = "",
    expected_hypium_spec: str = "",
    expected_methods: list[str] | None = None,
) -> dict[str, Any]:
    """Validate the simple sum/pass contract against its point evidence."""
    if payload.get("protocol") != PROTOCOL or payload.get("protocol_version") != PROTOCOL_VERSION:
        raise ValueError("unsupported Hypium result protocol")
    if expected_instance_id and payload.get("instance_id") != expected_instance_id:
        raise ValueError("structured result instance_id mismatch")
    if expected_hypium_spec and payload.get("hypium_spec") != expected_hypium_spec:
        raise ValueError("structured result hypium_spec mismatch")

    points = payload.get("points")
    if not isinstance(points, list) or not all(isinstance(point, dict) for point in points):
        raise ValueError("structured result points must be a list of objects")
    methods = [str(point.get("method") or "") for point in points]
    if any(not method for method in methods) or len(methods) != len(set(methods)):
        raise ValueError("structured result contains empty or duplicate methods")
    if expected_methods is not None and methods != list(expected_methods):
        raise ValueError("structured result canonical method set/order mismatch")
    statuses = [str(point.get("status") or "") for point in points]
    if any(status not in STRUCTURED_POINT_STATUSES for status in statuses):
        raise ValueError("structured result contains an invalid point status")

    explicit_sum = len(points)
    explicit_pass = sum(status == PASS for status in statuses)
    expected_values = {
        "sum": explicit_sum,
        "pass": explicit_pass,
        "declared_count": explicit_sum,
        "tests_run": explicit_sum,
        "passed": explicit_pass,
    }
    for field, expected in expected_values.items():
        value = payload.get(field)
        if type(value) is not int or value != expected:
            raise ValueError(f"structured result {field} mismatch: {value!r} != {expected}")
    expected_counts = dict(sorted(Counter(statuses).items()))
    if payload.get("status_counts") != expected_counts:
        raise ValueError("structured result status_counts mismatch")
    if payload.get("complete") is True and any(status == NOT_REACHED for status in statuses):
        raise ValueError("complete structured result contains NOT_REACHED points")
    return payload


def load_payload(path: os.PathLike[str] | str) -> dict[str, Any]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("sidecar root must be a JSON object")
    return data
