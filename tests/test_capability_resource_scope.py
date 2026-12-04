import sys
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"engine"))
from graph import compile_graph
from workflow import capability_resource_ids,make_plan,validate_resource_decisions
class CapabilityResourceScopeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.graph=compile_graph()
    def test_glisse_family_but_not_unrelated_spring(self):
        ids=capability_resource_ids(self.graph,"capability.optics")
        self.assertIn("implementation.glisse.segmented-control",ids)
        self.assertNotIn("implementation.motion.spring",ids)
        plan=make_plan({"template":"page-refinement","query":"optical glass","signals":["optics"],"permissions":["optics"],"selected":["capability.optics"],"framework":"react","mode":"Operate"},self.graph)
        valid={"capability_resources":{"capability.optics":{"mode":"adopt","reason":"actual component","ids":["implementation.glisse.segmented-control"]}}}
        validate_resource_decisions(plan,valid,self.graph)
        valid["capability_resources"]["capability.optics"]["ids"]=["implementation.motion.spring"]
        with self.assertRaises(ValueError):validate_resource_decisions(plan,valid,self.graph)
