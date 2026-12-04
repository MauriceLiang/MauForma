import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"verification/tools"))
from search_design_studies import select, validate, load
from route_references import plan

class StudyTests(unittest.TestCase):
    def test_catalog(self):
        self.assertEqual(validate(),[])
        self.assertEqual(len(load()["studies"]),16)
    def test_broad_craft_and_narrow(self):
        r=plan(stage="design",intent="polish",broad=True)
        self.assertIn("craft",[x["route"] for x in r["read_now"]+r["pending_reads"]])
        r=plan(stage="design",intent="fix",signals=["edge"])
        self.assertNotIn("craft",[x["route"] for x in r["read_now"]+r["pending_reads"]])
    def test_chinese_is_hint(self):
        r=select(mode="Operate",stage="design",query="相关指标卡片太多")
        self.assertIsNone(r["primary"])
        self.assertIn("usage",[x["id"] for x in r["unconfirmedHints"]])
    def test_confirmed_facet(self):
        r=select(mode="Operate",stage="design",facets=["shared-metrics"],query="用量")
        self.assertEqual(r["primary"]["id"],"usage")
        self.assertEqual(r["primary"]["level"],"design-study")
        routed=plan(stage="design",intent="polish",mode="Operate",broad=True,craft_facets=["shared-metrics"])
        self.assertEqual(routed["study_plan"]["primary"]["id"],"usage")
    def test_mode_and_permission(self):
        r=select(mode="Operate",stage="design",facets=["pointer-feedback"],query="webgl")
        self.assertEqual(r["primary"]["id"],"graph")
        r=select(mode="Experience",stage="implement",facets=["pointer-feedback"])
        self.assertEqual(r["primary"]["id"],"graph")
        self.assertIn("elastic-interaction",[x["id"] for x in r["blocked"]])
        r=select(mode="Experience",stage="implement",facets=["pointer-feedback"],allow=["creative-scene"],gpu=True)
        self.assertIn("elastic-interaction",[x["id"] for x in [r["primary"],*r["supporting"]]])
    def test_media_required(self):
        r=select(mode="Persuade",stage="design",facets=["media-composition"],allow=["creative-scene"])
        self.assertIn("hardware-launch",[x["id"] for x in r["blocked"]])
    def test_no_false_product_quality(self):
        db=load();db["studies"][0]["level"]="product-reference"
        self.assertTrue(any("unsupported product reference" in e for e in validate(db)))
    def test_invalid_facet(self):
        with self.assertRaises(ValueError):select(mode="Operate",stage="design",facets=["bogus"])

    def test_continuity_resource_match(self):
        r=plan(stage="design",intent="polish",mode="Operate",signals=["continuity"],craft_facets=["shared-element","route-continuity"])
        self.assertEqual(r["study_plan"]["primary"]["id"],"continuity")
        self.assertIn("verification/tools/validate_continuity_graph.py",r["mandatory_acceptance_candidates"])
        r=select(mode="Operate",stage="design",query="共享元素页面切换")
        self.assertIsNone(r["primary"])
        self.assertIn("continuity",[x["id"] for x in r["unconfirmedHints"]])
