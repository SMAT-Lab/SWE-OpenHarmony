#!/usr/bin/env python3
"""Download and SHA-256 verify prebuilt SWE-OpenHarmony Gold HAP binaries.

Prebuilt Gold HAP binaries (~185 MB uncompressed, ~63 MB compressed) are hosted outside
the Git repository (Hugging Face Dataset Hub or GitHub Releases) to keep the code
repository lightweight.

Supported sources:
  1. Hugging Face Dataset Hub archive (default layout):
       python scripts/download_gold_haps.py --hf-repo <org/SWE-OpenHarmony>
     Respects the HF_ENDPOINT environment variable (default: https://huggingface.co).
  2. Direct archive URL (e.g., GitHub Release asset):
       python scripts/download_gold_haps.py --archive-url https://github.com/<org>/<repo>/releases/download/v1.0/swe-openharmony-v1.0-gold-haps.tar.gz
  3. Per-file base URL (or HF per-file mode with --per-file):
       python scripts/download_gold_haps.py --base-url https://.../gold_haps --instances amaze_001_text-editor-tools-spec
  4. Local downloaded archive:
       python scripts/download_gold_haps.py --local-archive /path/to/swe-openharmony-v1.0-gold-haps.tar.gz
  5. Verify already-downloaded HAPs only:
       python scripts/download_gold_haps.py --verify-only
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sys
import tarfile
import tempfile
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

DEFAULT_ARCHIVE_NAME = "swe-openharmony-v1.0-gold-haps.tar.gz"
DEFAULT_HF_REPO = "mathieu123/SWE-OpenHarmony"
ROOT = Path(__file__).resolve().parents[1]


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_rows(manifest: Path, instance_filter: list[str] | None = None) -> list[dict[str, Any]]:
    rows = [
        json.loads(line)
        for line in manifest.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    if not instance_filter:
        return rows
    wanted = set(instance_filter)
    selected = [row for row in rows if row["instance_id"] in wanted]
    missing = wanted - {row["instance_id"] for row in selected}
    if missing:
        raise SystemExit(f"Unknown instance_id(s): {', '.join(sorted(missing))}")
    return selected


def download_url(url: str, destination: Path, token: str = "") -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    headers = {"User-Agent": "swe-openharmony-downloader/1.0"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    tmp = destination.with_suffix(destination.suffix + ".part")
    try:
        with urllib.request.urlopen(req, timeout=120) as resp, tmp.open("wb") as out:
            shutil.copyfileobj(resp, out, length=1024 * 1024)
        tmp.replace(destination)
    except Exception:
        tmp.unlink(missing_ok=True)
        raise


def extract_archive(
    archive_path: Path,
    root: Path,
    rows: list[dict[str, Any]],
    *,
    force: bool = False,
) -> int:
    wanted_paths = {row["gold_hap"]: row for row in rows}
    extracted = 0
    with tarfile.open(archive_path, "r:*") as tf:
        for member in tf.getmembers():
            if not member.isfile():
                continue
            normalized = member.name.lstrip("./").replace("\\", "/")
            if normalized not in wanted_paths:
                continue
            target = (root / normalized).resolve()
            if root.resolve() not in target.parents:
                raise ValueError(f"Archive member escapes repository root: {member.name}")
            row = wanted_paths[normalized]
            if not force and target.is_file() and sha256_file(target) == row["gold_hap_sha256"]:
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            src = tf.extractfile(member)
            if src is None:
                continue
            tmp = target.with_suffix(".hap.part")
            try:
                with src, tmp.open("wb") as out:
                    shutil.copyfileobj(src, out, length=1024 * 1024)
                actual = sha256_file(tmp)
                if actual != row["gold_hap_sha256"]:
                    raise ValueError(
                        f"SHA-256 mismatch for {normalized}: {actual} != {row['gold_hap_sha256']}"
                    )
                tmp.replace(target)
                extracted += 1
            except Exception:
                tmp.unlink(missing_ok=True)
                raise
    return extracted


def verify_rows(root: Path, rows: list[dict[str, Any]]) -> tuple[int, list[str]]:
    ok = 0
    errors: list[str] = []
    for row in rows:
        hap_rel = row["gold_hap"]
        target = root / hap_rel
        if not target.is_file():
            errors.append(f"MISSING {row['instance_id']} ({hap_rel})")
            continue
        actual = sha256_file(target)
        expected = row["gold_hap_sha256"]
        if actual != expected:
            errors.append(
                f"MISMATCH {row['instance_id']} ({hap_rel}): {actual} != {expected}"
            )
            continue
        ok += 1
    return ok, errors


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--manifest", type=Path, help="Path to a2h/instances.jsonl")
    parser.add_argument(
        "--hf-repo",
        default=os.environ.get("SWE_OH_HF_REPO", DEFAULT_HF_REPO),
        help=f"Hugging Face dataset repo ID (default: {DEFAULT_HF_REPO}; override via SWE_OH_HF_REPO).",
    )
    parser.add_argument(
        "--hf-revision",
        default="main",
        help="Hugging Face git revision/branch/tag (default: main).",
    )
    parser.add_argument(
        "--archive-name",
        default=DEFAULT_ARCHIVE_NAME,
        help=f"Archive filename on HF/Release (default: {DEFAULT_ARCHIVE_NAME}).",
    )
    parser.add_argument(
        "--per-file",
        action="store_true",
        help="Download individual gold_haps/<id>.hap files instead of the tarball archive.",
    )
    parser.add_argument(
        "--archive-url",
        default="",
        help="Direct HTTP(S) URL to swe-openharmony-v1.0-gold-haps.tar.gz.",
    )
    parser.add_argument(
        "--base-url",
        default="",
        help="Base HTTP(S) URL hosting individual *.hap files (e.g. https://.../gold_haps).",
    )
    parser.add_argument(
        "--local-archive",
        type=Path,
        help="Path to an already-downloaded local swe-openharmony-v1.0-gold-haps.tar.gz.",
    )
    parser.add_argument(
        "--instances",
        nargs="*",
        help="Optional subset of instance_ids to download/verify.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Re-download / overwrite existing valid HAP files.",
    )
    parser.add_argument(
        "--verify-only",
        action="store_true",
        help="Only verify already-downloaded HAP files against manifest SHA-256 digests.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    root = args.root.resolve()
    manifest = (args.manifest or root / "a2h" / "instances.jsonl").resolve()
    rows = load_rows(manifest, args.instances)
    hf_token = os.environ.get("HF_TOKEN", "").strip()
    hf_endpoint = os.environ.get("HF_ENDPOINT", "https://huggingface.co").rstrip("/")

    if args.verify_only:
        ok, errors = verify_rows(root, rows)
        print(f"Verified {ok}/{len(rows)} Gold HAP(s).")
        for err in errors:
            print(f"  {err}", file=sys.stderr)
        return 0 if not errors else 1

    if args.local_archive:
        archive = args.local_archive.expanduser().resolve()
        if not archive.is_file():
            raise SystemExit(f"Local archive not found: {archive}")
        extracted = extract_archive(archive, root, rows, force=args.force)
        print(f"Extracted {extracted} Gold HAP(s) from {archive}.")
    elif args.archive_url or (args.hf_repo and not args.per_file):
        url = args.archive_url or (
            f"{hf_endpoint}/datasets/{args.hf_repo}/resolve/{args.hf_revision}/{args.archive_name}"
        )
        print(f"Downloading archive: {url}")
        with tempfile.TemporaryDirectory() as tmpdir:
            archive = Path(tmpdir) / args.archive_name
            download_url(url, archive, token=hf_token if args.hf_repo else "")
            extracted = extract_archive(archive, root, rows, force=args.force)
            print(f"Extracted {extracted} Gold HAP(s).")
    elif args.base_url or (args.hf_repo and args.per_file):
        base = args.base_url.rstrip("/") if args.base_url else (
            f"{hf_endpoint}/datasets/{args.hf_repo}/resolve/{args.hf_revision}/gold_haps"
        )
        downloaded = 0
        for idx, row in enumerate(rows, 1):
            target = root / row["gold_hap"]
            if not args.force and target.is_file() and sha256_file(target) == row["gold_hap_sha256"]:
                continue
            fname = Path(row["gold_hap"]).name
            url = f"{base}/{fname}"
            print(f"[{idx}/{len(rows)}] Downloading {fname} ...")
            download_url(url, target, token=hf_token if args.hf_repo else "")
            actual = sha256_file(target)
            if actual != row["gold_hap_sha256"]:
                target.unlink(missing_ok=True)
                raise SystemExit(
                    f"SHA-256 mismatch for {fname}: {actual} != {row['gold_hap_sha256']}"
                )
            downloaded += 1
        print(f"Downloaded {downloaded} Gold HAP(s).")
    else:
        raise SystemExit(
            "Specify one source: --hf-repo <org/repo>, --archive-url <url>, "
            "--base-url <url>, --local-archive <file>, or --verify-only."
        )

    ok, errors = verify_rows(root, rows)
    print(f"Verification complete: {ok}/{len(rows)} Gold HAP(s) match manifest SHA-256.")
    for err in errors:
        print(f"  {err}", file=sys.stderr)
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
