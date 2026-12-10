from __future__ import annotations
import hashlib, importlib.util, json, tempfile, unittest
from pathlib import Path

PATH = Path(__file__).with_name("phase2_checkpoint.py")
spec = importlib.util.spec_from_file_location("p2", PATH); p2 = importlib.util.module_from_spec(spec); spec.loader.exec_module(p2)

class Phase2CheckpointTest(unittest.TestCase):
    def fixture(self, root: Path):
        values = {
            "visual_gate": {"input_identity":"input-1","states": [{"state_id":"s","verdict":"PASS","deferred":True,"selected_for_final_sampling":True,"final_sampling":True,"cache_used":False,"cache_valid":False}]},
            "review": {"input_identity":"input-1","reviewer":"a2h-test-reviewer","review_stage":"phase2","dispatch_id":"dispatch-1","independent":True,"verdict":"PASS"},
            "resource_audit": {"input_identity":"input-1","resource_gate":"PASS","launcher_icon_wired":"PASS"},
            "ui_freeze": {"status":"FROZEN","input_identity":"input-1"},
        }
        refs={}
        for name,data in values.items():
            path=root/f"{name}.json"; path.write_text(json.dumps(data),encoding="utf-8")
            refs[name]={"path":path.name,"sha256":hashlib.sha256(path.read_bytes()).hexdigest()}
        return {"phase":2,"current_input_identity":"input-1","artifacts":refs}, values
    def test_finalizer_binds_artifacts_and_is_deterministic(self):
        with tempfile.TemporaryDirectory() as d:
            req,_=self.fixture(Path(d)); a=p2.finalize_phase2(req,Path(d)); b=p2.finalize_phase2(req,Path(d))
            self.assertEqual(a,b); self.assertEqual(a["manifest_projection"]["phase2_checkpoint_sha256"],a["checkpoint"]["checkpoint_sha256"])
    def test_reviewer_verdict_gates_freeze(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); req,vals=self.fixture(root); vals["review"]["verdict"]="FAIL"; path=root/"review.json"; path.write_text(json.dumps(vals["review"])); req["artifacts"]["review"]["sha256"]=hashlib.sha256(path.read_bytes()).hexdigest()
            with self.assertRaisesRegex(p2.GateError,"reviewer PASS"): p2.finalize_phase2(req,root)
    def test_resource_fields_require_exact_pass(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); req,vals=self.fixture(root); vals["resource_audit"]["launcher_icon_wired"]="SKIPPED"; path=root/"resource_audit.json"; path.write_text(json.dumps(vals["resource_audit"])); req["artifacts"]["resource_audit"]["sha256"]=hashlib.sha256(path.read_bytes()).hexdigest()
            with self.assertRaisesRegex(p2.GateError,"both equal PASS"): p2.finalize_phase2(req,root)
    def test_deferred_or_selected_state_cannot_use_cache_at_final_sampling(self):
        for deferred, selected in ((True, False), (False, True)):
            with self.subTest(deferred=deferred, selected=selected), tempfile.TemporaryDirectory() as d:
                root=Path(d); req,vals=self.fixture(root); state=vals["visual_gate"]["states"][0]; state.update({"deferred":deferred,"selected_for_final_sampling":selected,"cache_used":True,"cache_valid":True}); path=root/"visual_gate.json"; path.write_text(json.dumps(vals["visual_gate"])); req["artifacts"]["visual_gate"]["sha256"]=hashlib.sha256(path.read_bytes()).hexdigest()
                with self.assertRaisesRegex(p2.GateError,"uncached final sampling"): p2.finalize_phase2(req,root)
    def test_unselected_state_may_use_current_cache_valid_pass(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); req,vals=self.fixture(root); state=vals["visual_gate"]["states"][0]; state.update({"deferred":False,"selected_for_final_sampling":False,"final_sampling":False,"cache_used":True,"cache_valid":True}); path=root/"visual_gate.json"; path.write_text(json.dumps(vals["visual_gate"])); req["artifacts"]["visual_gate"]["sha256"]=hashlib.sha256(path.read_bytes()).hexdigest()
            self.assertEqual(p2.finalize_phase2(req,root)["checkpoint"]["status"],"PASS")
    def test_reviewer_requires_phase2_dispatch_identity(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); req,vals=self.fixture(root); vals["review"].pop("dispatch_id"); path=root/"review.json"; path.write_text(json.dumps(vals["review"])); req["artifacts"]["review"]["sha256"]=hashlib.sha256(path.read_bytes()).hexdigest()
            with self.assertRaisesRegex(p2.GateError,"reviewer dispatch"): p2.finalize_phase2(req,root)
    def test_hash_and_current_input_identity_gate(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); req,_=self.fixture(root); req["artifacts"]["review"]["sha256"]="0"*64
            with self.assertRaisesRegex(p2.GateError,"hash mismatch"): p2.finalize_phase2(req,root)
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); req,vals=self.fixture(root); vals["resource_audit"]["input_identity"]="stale"; path=root/"resource_audit.json"; path.write_text(json.dumps(vals["resource_audit"])); req["artifacts"]["resource_audit"]["sha256"]=hashlib.sha256(path.read_bytes()).hexdigest()
            with self.assertRaisesRegex(p2.GateError,"input identity mismatch"): p2.finalize_phase2(req,root)
if __name__=="__main__": unittest.main()
