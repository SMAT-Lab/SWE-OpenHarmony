#!/usr/bin/env python3
"""Verify that all external UI Base repositories and pinned base commits are publicly reachable."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def check_commit_api(repo_url: str, commit: str) -> tuple[bool, str]:
    owner_repo = repo_url.rstrip("/").replace("https://github.com/", "")
    api_url = f"https://api.github.com/repos/{owner_repo}/commits/{commit}"
    req = urllib.request.Request(
        api_url,
        headers={
            "User-Agent": "swe-openharmony-verify-shells/1.0",
            "Accept": "application/vnd.github+json",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        sha = data.get("sha", "")
        date = (data.get("commit") or {}).get("committer", {}).get("date", "")
        if sha.lower() == commit.lower():
            return True, f"API OK ({sha[:10]}, {date[:10]})"
        return False, f"SHA mismatch ({sha})"
    except urllib.error.HTTPError as exc:
        return False, f"HTTP {exc.code}: {exc.reason}"
    except Exception as exc:
        return False, str(exc)


def check_repo_git(repo_url: str, base_ref: str) -> tuple[bool, str]:
    cp = subprocess.run(
        ["git", "ls-remote", repo_url, base_ref],
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    if cp.returncode != 0:
        return False, (cp.stderr or cp.stdout).strip().splitlines()[-1] if (cp.stderr or cp.stdout).strip() else f"exit {cp.returncode}"
    line = cp.stdout.strip().splitlines()[0] if cp.stdout.strip() else ""
    return (True, f"git ls-remote OK ({line.split()[0][:10]})") if line else (False, "ref not found")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--manifest",
        type=Path,
        default=ROOT / "a2h" / "instances.jsonl",
    )
    parser.add_argument(
        "--mode",
        choices=("auto", "api", "git"),
        default="auto",
        help="Verification method: GitHub REST API, git ls-remote, or auto (API then git fallback).",
    )
    args = parser.parse_args()

    rows = [
        json.loads(line)
        for line in args.manifest.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    unique_repos = sorted({
        (r["app"], r["repo"], r["repo_url"], r["base_commit"], r.get("base_ref", "refs/heads/main"))
        for r in rows
    })

    failures = 0
    for app, repo, repo_url, commit, base_ref in unique_repos:
        ok = False
        detail = ""
        if args.mode in ("auto", "api"):
            ok, detail = check_commit_api(repo_url, commit)
        if not ok and args.mode in ("auto", "git"):
            ok, detail = check_repo_git(repo_url, base_ref)
        status = "PASS" if ok else "FAIL"
        if not ok:
            failures += 1
        print(f"[{status}] {app:15s} {repo:26s} {commit[:10]}  {detail}")

    print(f"\nVerified {len(unique_repos) - failures}/{len(unique_repos)} UI Base repositories.")
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
