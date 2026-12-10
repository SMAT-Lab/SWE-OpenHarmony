from __future__ import annotations

import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock


MODULE_PATH = Path(__file__).with_name("visual_judge_codex.py")
SPEC = importlib.util.spec_from_file_location("visual_bridge", MODULE_PATH)
module = importlib.util.module_from_spec(SPEC)
assert SPEC.loader
SPEC.loader.exec_module(module)


class VisualBridgeCompatibilityTest(unittest.TestCase):
    def test_android_defaults_and_path_fields_are_unchanged(self):
        expected = ["android_screenshot", "harmony_screenshot", "side_by_side",
                    "android_view_tree", "harmony_view_tree", "structure_diff",
                    "text_diff", "resource_diff", "geometry_diff", "reference_xml_gate",
                    "visual_metric_prefilter", "visual_rerun_plan",
                    "control_inventory_alignment", "reachability_probe"]
        self.assertEqual(module.PATH_FIELDS, expected)
        case = module.apply_source_aliases({"android_screenshot": "a.png", "android_view_tree": "a.xml"})
        self.assertEqual(case["source_platform"], "android")
        self.assertEqual(case["source_screenshot"], "a.png")

    def test_ios_aliases_populate_legacy_fields(self):
        case = module.apply_source_aliases({"source_platform": "ios",
                                            "source_screenshot": "ios.png",
                                            "source_view_tree": "ios.json"})
        self.assertEqual(case["android_screenshot"], "ios.png")
        self.assertEqual(case["android_view_tree"], "ios.json")

    def test_normalized_state_id_collisions_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "collision"):
            module.validate_unique_state_ids([{"state_id": "a/b"}, {"state_id": "a b"}])

    def test_visual_requires_nonempty_mandatory_values(self):
        lines = [f"{key}: value" for key in module.REQUIRED_OUTPUT_KEYS]
        lines[module.REQUIRED_OUTPUT_KEYS.index("state")] = "state: state-1"
        lines[module.REQUIRED_OUTPUT_KEYS.index("verdict")] = "verdict: FAIL"
        lines[module.REQUIRED_OUTPUT_KEYS.index("evidence_used")] = "evidence_used:"
        valid, errors = module.validate_output("\n".join(lines), "state-1", has_images=True)
        self.assertFalse(valid)
        self.assertIn("empty value: evidence_used", errors)

    def test_run_one_requires_readable_source_and_target_images(self):
        with tempfile.TemporaryDirectory() as temporary:
            args = type("Args", (), {"work_dir": temporary, "out_dir": temporary,
                "max_file_chars": 100, "keep_prompts": False})()
            with self.assertRaisesRegex(ValueError, "source and target"):
                module.run_one({"state_id": "missing", "source_screenshot": "missing.png",
                                "harmony_screenshot": "missing-target.png"}, 1, args, "contract")

    def test_no_image_output_cannot_pass(self):
        lines = [f"{key}: value" for key in module.REQUIRED_OUTPUT_KEYS]
        lines[module.REQUIRED_OUTPUT_KEYS.index("state")] = "state: state-1"
        lines[module.REQUIRED_OUTPUT_KEYS.index("verdict")] = "verdict: PASS"
        valid, errors = module.validate_output("\n".join(lines), "state-1", has_images=False)
        self.assertFalse(valid)
        self.assertTrue(any("forbidden" in error for error in errors))

    def test_verdict_and_schema_consistency_is_strict(self):
        def output(**overrides):
            values = {key: "value" for key in module.REQUIRED_OUTPUT_KEYS}
            values.update({"state": "state-1", "verdict": "PASS",
                           "structural_match": "PASS", "visual_match": "PASS",
                           "reachability_match": "PASS", "triage_bucket": "PASS",
                           "blocking_differences": "none", "should_pass_phase2": "true"})
            values.update(overrides)
            return "\n".join(f"{key}: {values[key]}" for key in module.REQUIRED_OUTPUT_KEYS)
        valid, errors = module.validate_output(output(), "state-1", has_images=True)
        self.assertTrue(valid, errors)
        valid, errors = module.validate_output(
            output(verdict="FAIL", should_pass_phase2="true", triage_bucket="PASS"),
            "state-1", has_images=True)
        self.assertFalse(valid)
        self.assertTrue(any("FAIL requires" in error for error in errors))
        valid, errors = module.validate_output(
            output(verdict="PASS", blocking_differences="major mismatch"),
            "state-1", has_images=True)
        self.assertFalse(valid)
        self.assertIn("PASS cannot contain blocking differences", errors)

    def test_invalid_output_retries_exactly_once(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary); (root / "source.png").write_bytes(b"image"); (root / "target.png").write_bytes(b"image2")
            out = root / "out"; out.mkdir()
            args = type("Args", (), {"work_dir": str(root), "out_dir": str(out), "max_file_chars": 100,
                "keep_prompts": False, "codex_bin": "codex", "model": "gpt", "json_events": False,
                "timeout_seconds": 1})()
            calls = []
            def fake_run(cmd, **kwargs):
                calls.append(kwargs["input"]); final = Path(cmd[cmd.index("-o") + 1])
                final.write_text("invalid", encoding="utf-8")
                return type("Proc", (), {"returncode": 0, "stderr": "", "stdout": ""})()
            with mock.patch.object(module.subprocess, "run", side_effect=fake_run):
                result = module.run_one({"state_id":"s","source_screenshot":"source.png","harmony_screenshot":"target.png"},1,args,"contract")
            self.assertEqual(len(calls), 2); self.assertEqual(result["attempt_count"], 2); self.assertEqual(result["status"], "INVALID")


if __name__ == "__main__":
    unittest.main()
