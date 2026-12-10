#!/usr/bin/env python3
"""Validate that a SWE-OpenHarmony checkout contains every required dataset artifact.

By default this checks all Git-tracked benchmark artifacts (70 Specs, 301 canonical
Hypium test methods, 7 Hypium packages, 70 materialized English specs, 70 gold diffs,
checksums manifest, and declared runtime resources).

Pass ``--require-gold-haps`` after running ``scripts/download_gold_haps.py`` to also
verify all 70 downloaded Gold HAP binaries against their manifest SHA-256 digests.
"""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
import subprocess
import sys
from pathlib import Path
from typing import Any, Iterable

RESOURCE_VARIABLE = "DATASET_RUNTIME_RESOURCES"
CHECKSUM_FILE = "gold_haps/checksums.sha256"


class DatasetPreflightError(ValueError):
    """Raised when a checkout cannot deterministically execute the declared dataset."""


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _relative_path(root: Path, value: Any, label: str) -> tuple[str, Path]:
    if not isinstance(value, str) or not value or "\\" in value:
        raise DatasetPreflightError(f"{label} must be a normalized repository-relative path")
    relative = Path(value)
    if relative.is_absolute() or ".." in relative.parts or relative.as_posix() != value:
        raise DatasetPreflightError(f"{label} must be a normalized repository-relative path")
    path = (root / relative).resolve()
    if root.resolve() not in path.parents:
        raise DatasetPreflightError(f"{label} escapes the repository: {value}")
    return value, path


def tracked_files(root: Path) -> set[str]:
    result = subprocess.run(
        ["git", "-C", str(root), "ls-files", "-z"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    if result.returncode:
        detail = result.stderr.decode("utf-8", errors="replace").strip()
        raise DatasetPreflightError(f"git ls-files failed: {detail}")
    return {
        item.decode("utf-8", errors="strict")
        for item in result.stdout.split(b"\0")
        if item
    }


def _require_tracked_file(
    root: Path, value: Any, label: str, tracked: set[str]
) -> tuple[str, Path]:
    relative, path = _relative_path(root, value, label)
    if relative not in tracked:
        raise DatasetPreflightError(
            f"{label} is not tracked and will be absent from a clean checkout: {relative}"
        )
    if not path.is_file():
        raise DatasetPreflightError(f"{label} does not exist: {relative}")
    return relative, path


def load_manifest(path: Path) -> list[dict[str, Any]]:
    rows = []
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        value = json.loads(line)
        if not isinstance(value, dict):
            raise DatasetPreflightError(f"{path}:{line_number}: row must be an object")
        rows.append(value)
    if not rows:
        raise DatasetPreflightError("manifest contains no rows")
    return rows


def load_checksums_file(path: Path) -> dict[str, str]:
    mapping: dict[str, str] = {}
    for line_number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        if len(parts) != 2:
            raise DatasetPreflightError(f"{path}:{line_number}: invalid checksum entry")
        digest, name = parts
        if len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
            raise DatasetPreflightError(f"{path}:{line_number}: invalid SHA256 digest")
        mapping[name] = digest
    return mapping


def declared_resources(source: Path) -> dict[str, str]:
    tree = ast.parse(source.read_text(encoding="utf-8-sig"), filename=str(source))
    declarations = []
    for node in tree.body:
        if isinstance(node, (ast.Assign, ast.AnnAssign)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            if any(
                isinstance(target, ast.Name) and target.id == RESOURCE_VARIABLE
                for target in targets
            ):
                declarations.append(node.value)
    if not declarations:
        return {}
    if len(declarations) != 1:
        raise DatasetPreflightError(
            f"{source}: {RESOURCE_VARIABLE} must be assigned exactly once"
        )
    try:
        value = ast.literal_eval(declarations[0])
    except (ValueError, TypeError) as exc:
        raise DatasetPreflightError(
            f"{source}: {RESOURCE_VARIABLE} must be a literal path-to-SHA256 dictionary"
        ) from exc
    if not isinstance(value, dict) or not value:
        raise DatasetPreflightError(
            f"{source}: {RESOURCE_VARIABLE} must be a non-empty dictionary"
        )
    if not all(
        isinstance(path, str)
        and isinstance(digest, str)
        and len(digest) == 64
        and digest == digest.lower()
        and all(character in "0123456789abcdef" for character in digest)
        for path, digest in value.items()
    ):
        raise DatasetPreflightError(
            f"{source}: {RESOURCE_VARIABLE} requires string paths and lowercase SHA256 values"
        )
    return value


def validate_dataset(
    root: Path,
    manifest: Path,
    tracked: set[str] | None = None,
    *,
    require_gold_haps: bool = False,
) -> dict[str, int]:
    root = root.resolve()
    tracked = tracked_files(root) if tracked is None else tracked
    rows = load_manifest(manifest)
    seen_instances: set[str] = set()
    hypium_dirs: set[str] = set()
    gold_haps_verified = 0

    checksums: dict[str, str] | None = None
    if CHECKSUM_FILE in tracked and (root / CHECKSUM_FILE).is_file():
        checksums = load_checksums_file(root / CHECKSUM_FILE)

    for index, row in enumerate(rows, 1):
        instance_id = row.get("instance_id")
        if not isinstance(instance_id, str) or not instance_id or instance_id in seen_instances:
            raise DatasetPreflightError(
                f"manifest row {index} has an invalid or duplicate instance_id"
            )
        seen_instances.add(instance_id)

        active = row.get("active_test_methods")
        methods = row.get("test_target_methods")
        if type(active) is not int or not isinstance(methods, list) or active != len(methods):
            raise DatasetPreflightError(
                f"{instance_id}: active_test_methods differs from test_target_methods"
            )

        # Verify external UI Base repository pinning metadata
        repo_url = row.get("repo_url")
        base_commit = row.get("base_commit")
        if not isinstance(repo_url, str) or not repo_url.startswith("https://"):
            raise DatasetPreflightError(f"{instance_id}: missing or invalid repo_url")
        if (
            not isinstance(base_commit, str)
            or len(base_commit) != 40
            or any(c not in "0123456789abcdef" for c in base_commit)
        ):
            raise DatasetPreflightError(f"{instance_id}: invalid 40-char base_commit")

        # Verify materialized spec matches inline spec exactly
        _, spec_path = _require_tracked_file(
            root, row.get("spec_file"), f"{instance_id}.spec_file", tracked
        )
        inline_spec = row.get("spec")
        if not isinstance(inline_spec, str) or not inline_spec.strip():
            raise DatasetPreflightError(f"{instance_id}: inline spec is empty")
        if spec_path.read_bytes().decode("utf-8") != inline_spec:
            raise DatasetPreflightError(
                f"{instance_id}: materialized spec_file differs from inline spec"
            )

        # Verify Hypium evaluator files
        hypium_dir = row.get("hypium_dir")
        wrapper = row.get("wrapper_file")
        if (
            not isinstance(hypium_dir, str)
            or not isinstance(wrapper, str)
            or not wrapper.startswith(hypium_dir + "/")
        ):
            raise DatasetPreflightError(f"{instance_id}: wrapper_file is outside hypium_dir")
        hypium_dirs.add(hypium_dir)
        _require_tracked_file(
            root, row.get("wrapper_file"), f"{instance_id}.wrapper_file", tracked
        )
        _require_tracked_file(
            root, f"{hypium_dir}/run_specs.py", f"{instance_id}.runner", tracked
        )

        # Verify tracked gold_diff
        diff_rel, diff_path = _require_tracked_file(
            root, row.get("gold_diff"), f"{instance_id}.gold_diff", tracked
        )
        diff_expected = row.get("gold_diff_sha256")
        diff_actual = sha256_file(diff_path)
        if diff_expected != diff_actual:
            raise DatasetPreflightError(
                f"{instance_id}: gold_diff_sha256 mismatch for {diff_rel}: "
                f"{diff_actual} != {diff_expected}"
            )

        # Verify gold_hap metadata (and downloaded binary if present or required)
        hap_rel, hap_path = _relative_path(root, row.get("gold_hap"), f"{instance_id}.gold_hap")
        hap_expected = row.get("gold_hap_sha256")
        if (
            not isinstance(hap_expected, str)
            or len(hap_expected) != 64
            or any(c not in "0123456789abcdef" for c in hap_expected)
        ):
            raise DatasetPreflightError(f"{instance_id}: invalid gold_hap_sha256")
        if checksums is not None:
            hap_name = Path(hap_rel).name
            if checksums.get(hap_name) != hap_expected:
                raise DatasetPreflightError(
                    f"{instance_id}: {CHECKSUM_FILE} mismatch for {hap_name}"
                )
        if hap_path.is_file():
            hap_actual = sha256_file(hap_path)
            if hap_actual != hap_expected:
                raise DatasetPreflightError(
                    f"{instance_id}: gold_hap_sha256 mismatch for {hap_rel}: "
                    f"{hap_actual} != {hap_expected}"
                )
            gold_haps_verified += 1
        elif require_gold_haps:
            raise DatasetPreflightError(
                f"{instance_id}: gold_hap missing ({hap_rel}); run scripts/download_gold_haps.py first"
            )

    resources: dict[str, str] = {}
    for hypium_dir in sorted(hypium_dirs):
        _, source_root = _relative_path(root, hypium_dir, "hypium_dir")
        if not source_root.is_dir():
            raise DatasetPreflightError(f"hypium_dir does not exist: {hypium_dir}")
        for source in sorted(source_root.rglob("*.py")):
            for relative, expected in declared_resources(source).items():
                previous = resources.setdefault(relative, expected)
                if previous != expected:
                    raise DatasetPreflightError(
                        f"conflicting runtime resource digest: {relative}"
                    )

    for relative, expected in sorted(resources.items()):
        _, path = _require_tracked_file(root, relative, "runtime resource", tracked)
        actual = sha256_file(path)
        if actual != expected:
            raise DatasetPreflightError(
                f"runtime resource SHA256 mismatch for {relative}: {actual} != {expected}"
            )

    return {
        "instances": len(rows),
        "methods": sum(row["active_test_methods"] for row in rows),
        "hypium_packages": len(hypium_dirs),
        "runtime_resources": len(resources),
        "gold_haps_verified": gold_haps_verified,
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--root", type=Path, default=Path(__file__).resolve().parents[1]
    )
    parser.add_argument("--manifest", type=Path)
    parser.add_argument(
        "--require-gold-haps",
        action="store_true",
        help="Fail unless all prebuilt gold_haps/*.hap binaries are downloaded and match SHA-256.",
    )
    return parser


def main(argv: Iterable[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    root = args.root.resolve()
    manifest = (args.manifest or root / "a2h" / "instances.jsonl").resolve()
    try:
        summary = validate_dataset(
            root, manifest, require_gold_haps=args.require_gold_haps
        )
    except (OSError, SyntaxError, json.JSONDecodeError, DatasetPreflightError) as exc:
        print(f"dataset preflight error: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(summary, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
