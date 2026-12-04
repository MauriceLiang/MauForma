import importlib.util
import json
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def load(name,path):
    spec=importlib.util.spec_from_file_location(name,ROOT/path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module

class ExperimentContractTests(unittest.TestCase):
    def test_incomplete_template_never_certifies(self):
        module=load("experiment","verification/evaluation/validate_experiment.py")
        report=json.loads((ROOT/"verification/evaluation/experiment.template.json").read_text("utf-8"))
        self.assertEqual(module.validate(report),[])
        self.assertTrue(module.validate({**report,"blockers":[]}))
        self.assertTrue(module.validate({**report,"status":"EVIDENCE_RECORDED"}))
