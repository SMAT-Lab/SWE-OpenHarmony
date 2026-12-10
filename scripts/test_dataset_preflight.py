#!/usr/bin/env python3
"""Unit tests for the 70-Spec SWE-OpenHarmony static preflight."""

from __future__ import annotations

import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import dataset_preflight as subject


class DatasetPreflightTests(unittest.TestCase):
    def test_real_dataset_has_complete_70_spec_closure(self):
        root = Path(__file__).resolve().parents[1]
        result = subject.validate_dataset(root, root / "a2h" / "instances.jsonl")
        self.assertEqual(result["instances"], 70)
        self.assertEqual(result["methods"], 301)
        self.assertEqual(result["hypium_packages"], 7)
        self.assertEqual(result["runtime_resources"], 1)

    def test_missing_or_untracked_declared_resource_is_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            tracked, resource = self._fixture(root)
            resource.unlink()
            with self.assertRaisesRegex(subject.DatasetPreflightError, "does not exist"):
                subject.validate_dataset(root, root / "a2h" / "instances.jsonl", tracked)
            resource.write_bytes(b"fixture")
            tracked.remove("fixtures/data.bin")
            with self.assertRaisesRegex(subject.DatasetPreflightError, "not tracked"):
                subject.validate_dataset(root, root / "a2h" / "instances.jsonl", tracked)

    def test_runtime_resource_hash_drift_is_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            tracked, resource = self._fixture(root)
            resource.write_bytes(b"changed")
            with self.assertRaisesRegex(subject.DatasetPreflightError, "SHA256 mismatch"):
                subject.validate_dataset(root, root / "a2h" / "instances.jsonl", tracked)

    def test_require_gold_haps_flag_enforces_downloaded_hap(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            tracked, _ = self._fixture(root, include_hap=False)
            summary = subject.validate_dataset(root, root / "a2h" / "instances.jsonl", tracked)
            self.assertEqual(summary["gold_haps_verified"], 0)
            with self.assertRaisesRegex(subject.DatasetPreflightError, "gold_hap missing"):
                subject.validate_dataset(
                    root, root / "a2h" / "instances.jsonl", tracked, require_gold_haps=True
                )

    def test_spec_file_mismatch_is_rejected(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            tracked, _ = self._fixture(root)
            (root / "a2h/benchmark_specs/sample.md").write_text("tampered\n", encoding="utf-8")
            with self.assertRaisesRegex(subject.DatasetPreflightError, "differs from inline spec"):
                subject.validate_dataset(root, root / "a2h" / "instances.jsonl", tracked)

    @staticmethod
    def _fixture(root: Path, *, include_hap: bool = True) -> tuple[set[str], Path]:
        hap_bytes = b"hap-binary\n"
        hap_sha = hashlib.sha256(hap_bytes).hexdigest()
        spec_text = "# Sample Spec\n\nBehavior description.\n"
        files = {
            "a2h/instances.jsonl": b"",
            "a2h/benchmark_specs/sample.md": spec_text.encode("utf-8"),
            "gold_diffs/sample.patch": b"patch\n",
            "gold_haps/checksums.sha256": f"{hap_sha}  sample.hap\n".encode("utf-8"),
            "hypium/sample/py_tests/run_specs.py": b"",
            "hypium/sample/py_tests/spec_test.py": b"",
            "fixtures/data.bin": b"fixture",
        }
        for relative, payload in files.items():
            path = root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(payload)
        if include_hap:
            (root / "gold_haps/sample.hap").write_bytes(hap_bytes)
        resource_digest = hashlib.sha256(files["fixtures/data.bin"]).hexdigest()
        helper = root / "hypium/sample/py_tests/helpers.py"
        helper.write_text(
            f"DATASET_RUNTIME_RESOURCES = {{'fixtures/data.bin': '{resource_digest}'}}\n",
            encoding="utf-8",
        )
        files["hypium/sample/py_tests/helpers.py"] = helper.read_bytes()
        row = {
            "instance_id": "sample",
            "repo_url": "https://github.com/swe-openharmony/a2h-sample-ui-shell",
            "base_commit": "0" * 40,
            "active_test_methods": 1,
            "test_target_methods": ["sample.test"],
            "hypium_dir": "hypium/sample/py_tests",
            "wrapper_file": "hypium/sample/py_tests/spec_test.py",
            "spec_file": "a2h/benchmark_specs/sample.md",
            "spec": spec_text,
            "gold_diff": "gold_diffs/sample.patch",
            "gold_diff_sha256": hashlib.sha256(files["gold_diffs/sample.patch"]).hexdigest(),
            "gold_hap": "gold_haps/sample.hap",
            "gold_hap_sha256": hap_sha,
        }
        manifest = root / "a2h/instances.jsonl"
        manifest.write_text(json.dumps(row) + "\n", encoding="utf-8")
        return set(files), root / "fixtures/data.bin"


if __name__ == "__main__":
    unittest.main()
