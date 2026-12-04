import copy
import json
import sys
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"verification/tools"))
from validate_continuity_graph import validate
from route_references import plan

class ContinuityGraphTests(unittest.TestCase):
    def setUp(self):
        self.graph=json.loads((ROOT/"laboratory/fixtures/continuity-graph.example.json").read_text("utf-8"))
    def test_example(self):
        self.assertEqual(validate(self.graph),[])
    def test_different_scope_is_not_shared(self):
        self.graph["states"][1]["nodes"][1]["scope"]="different account"
        self.assertTrue(any("false shared identity" in x for x in validate(self.graph)))
    def test_duplicate_identity(self):
        n=copy.deepcopy(self.graph["states"][0]["nodes"][1]);n["id"]="second-tile";n["selector"]="#another-tile"
        self.graph["states"][0]["nodes"].append(n)
        self.assertTrue(any("duplicate endpoint" in x for x in validate(self.graph)))
    def test_unrelated_morph_rejected(self):
        self.graph["transitions"][2]["links"][-1]["treatment"]="shared-element"
        self.assertTrue(any("incompatible" in x for x in validate(self.graph)))
    def test_missing_reverse_and_unmapped(self):
        self.graph["transitions"].pop(1)
        self.graph["transitions"][0]["links"].pop()
        errors=validate(self.graph)
        self.assertTrue(any("reverse transition missing" in x for x in errors))
        self.assertTrue(any("unmapped" in x for x in errors))
    def test_unresolved_authority(self):
        self.graph["motionPolicy"]["authority"]="unresolved"
        self.assertTrue(any("unresolved" in x for x in validate(self.graph)))
    def test_expressive_requires_permission(self):
        self.graph["transitions"][0]["expressive"]=True
        self.assertTrue(any("not authorized" in x for x in validate(self.graph)))
    def test_no_wait_and_latest_intent(self):
        self.graph["transitions"][0]["blocksNavigation"]=True
        self.graph["transitions"][0]["latestIntentWins"]=False
        errors=validate(self.graph)
        self.assertTrue(any("gate navigation" in x for x in errors))
        self.assertTrue(any("latest intent" in x for x in errors))
    def test_confirmed_router(self):
        for stage in ("design","implement","verify"):
            r=plan(stage=stage,intent="polish",signals=["continuity"])
            self.assertEqual(r["read_now"][0]["path"],"knowledge/guides/spatial-motion-continuity.md")
            self.assertIn("verification/tools/validate_continuity_graph.py",r["mandatory_acceptance_candidates"])
        r=plan(stage="design",intent="fix",query="跨页面共享元素转场")
        self.assertFalse(r["read_now"])
        self.assertIn("continuity",[x["id"] for x in r["unconfirmed_hints"]])
