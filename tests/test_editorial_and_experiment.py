import importlib.util
import json
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def load(name,path):
    spec=importlib.util.spec_from_file_location(name,ROOT/path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module

class ExperimentContractTests(unittest.TestCase):
    def test_metric_extraction_does_not_invent_usage(self):
        import tempfile
        module=load("runner","verification/evaluation/run_experiment.py")
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/"events.jsonl"
            f.write_text("unstructured output\\n","utf-8")
            self.assertEqual(module.codex_metrics(f)["tokens"],"UNAVAILABLE")
            self.assertEqual(module.codex_metrics(f)["tool_calls"],"UNAVAILABLE")
            rows=[{"type":"thread.started","thread_id":"session-1"},{"type":"item.completed","item":{"type":"command_execution"}},{"type":"turn.completed","usage":{"input_tokens":8,"output_tokens":3}}]
            f.write_text("\n".join(json.dumps(x) for x in rows),"utf-8")
            self.assertEqual(module.codex_metrics(f),{"tokens":11,"tool_calls":1,"observed_session":"session-1"})

    def test_runner_template_has_balanced_arms(self):
        module=load("runner","verification/evaluation/run_experiment.py")
        cfg=json.loads((ROOT/"verification/evaluation/runner-config.template.json").read_text("utf-8"))
        self.assertEqual(set(cfg["commands"]),set(module.ARMS))
        self.assertGreaterEqual(cfg["repeats"],2)

    def test_artifact_hashes_detect_changes(self):
        import tempfile
        module=load("evidence","verification/evaluation/evidence.py")
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);row={"id":"one"}
            for k in module.ARTIFACTS:
                (root/k).write_text(k,"utf-8");row[k]=k
            report={"runs":[row]}
            report["artifact_manifest"]=module.artifact_manifest(report,root)
            self.assertEqual(module.verify_artifacts(report,root),[])
            (root/"transcript").write_text("changed","utf-8")
            self.assertTrue(module.verify_artifacts(report,root))
            row["transcript"]="../external"
            self.assertTrue(module.verify_artifacts(report,root))

    def test_incomplete_template_never_certifies(self):
        module=load("experiment","verification/evaluation/validate_experiment.py")
        report=json.loads((ROOT/"verification/evaluation/experiment.template.json").read_text("utf-8"))
        self.assertEqual(module.validate(report),[])
        self.assertTrue(module.validate({**report,"blockers":[]}))
        self.assertTrue(module.validate({**report,"status":"EVIDENCE_RECORDED"}))
