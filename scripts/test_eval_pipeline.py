#!/usr/bin/env python3
"""Unit tests for eval_pipeline helper logic and fixed-301-denominator accounting."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import eval_pipeline as subject


class EvalPipelineTests(unittest.TestCase):
    def test_runner_module_and_wrapper_stem_for_all_70_specs(self):
        instances = subject.load_instances()
        self.assertEqual(len(instances), 70)
        self.assertEqual(sum(r["active_test_methods"] for r in instances.values()), 301)
        for iid, inst in instances.items():
            module, stem = subject.runner_module_and_arg(inst)
            self.assertTrue(module.startswith("hypium.") and module.endswith(".py_tests.run_specs"), iid)
            self.assertTrue(stem.endswith("_test"), iid)

    def test_public_prompt_excludes_gold_and_hypium_paths(self):
        instances = subject.load_instances()
        sample = next(iter(instances.values()))
        prompt = subject.build_public_prompt(sample)
        self.assertIn(sample["instance_id"], prompt)
        self.assertIn(sample["base_commit"], prompt)
        self.assertNotIn("gold_diffs/", prompt)
        self.assertNotIn("gold_haps/", prompt)
        self.assertNotIn(sample["wrapper_file"], prompt)

    def test_fixed_denominator_summary_counts_missing_as_non_pass(self):
        instances = subject.load_instances()
        first_id = next(iter(instances))
        first_inst = instances[first_id]
        results = [
            {
                "instance_id": first_id,
                "status": "PASS",
                "passed": first_inst["active_test_methods"],
                "hypium": {
                    "passed": first_inst["active_test_methods"],
                    "strict_pass": True,
                },
            }
        ]
        summary = subject.aggregate_results(results, instances)
        self.assertEqual(summary["total_specs"], 70)
        self.assertEqual(summary["executed_specs"], 1)
        self.assertEqual(summary["full_resolved_specs"], 1)
        self.assertEqual(summary["fixed_method_denominator"], 301)
        self.assertEqual(summary["passed_methods"], first_inst["active_test_methods"])


if __name__ == "__main__":
    unittest.main()
