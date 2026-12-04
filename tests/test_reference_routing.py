"""Deterministic router contracts; not a test of agent comprehension."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "verification/tools"))
from route_references import plan, validate_catalog, load_catalog, lookup


class RoutingTests(unittest.TestCase):
    def route(self, **kw):
        return plan(**{"stage": "design", "intent": "fix", **kw})

    def test_index_coverage(self):
        self.assertEqual(validate_catalog(), [])

    def test_chinese_unsplit_and_english_boundaries(self):
        r = self.route(query="对话页面卡片太多，不要液态玻璃")
        ids = {x["id"] for x in r["unconfirmed_hints"]}
        self.assertTrue({"workspace", "layout", "optics"} <= ids)
        self.assertEqual(r["read_now"], [])
        self.assertEqual(r["status"], "needs_context")
        self.assertFalse(any(x["id"] == "charts" for x in self.route(query="paragraph")["unconfirmed_hints"]))

    def test_scope_and_permission(self):
        r = self.route(signals=["visual", "optics", "scroll"], exclude=["creative"])
        self.assertEqual({x["id"] for x in r["blocked_routes"]}, {"optics", "scroll"})
        self.assertNotIn("knowledge/guides/liquid-glass-optics.md", [x["path"] for x in r["read_now"]])
        r = self.route(signals=["optics"], allowed=["optics"])
        self.assertEqual(r["read_now"][0]["path"], "knowledge/guides/liquid-glass-optics.md")

    def test_stage_budget_and_pending(self):
        r = self.route(signals=["workspace", "layout", "visual", "navigation", "framework"], broad=True)
        self.assertEqual(len(r["read_now"]), 3)
        self.assertTrue(r["pending_reads"])
        self.assertEqual(r["deferred_routes"][0]["id"], "framework")
        self.assertIn("verification/tools/audit_surface_edges.mjs", r["mandatory_acceptance_candidates"])
        loaded = [x["path"] for x in r["read_now"]]
        next_r = self.route(signals=["workspace", "layout", "visual", "navigation", "framework"], broad=True, loaded=loaded)
        self.assertFalse(set(loaded) & {x["path"] for x in next_r["read_now"]})
        self.assertEqual(next_r["read_now"][0]["route"], "navigation")

    def test_actual_framework_and_no_implicit_creative(self):
        r = self.route(stage="implement", intent="shape", mode="Experience", framework="vue", signals=["components"])
        paths = {x["path"] for x in r["read_now"]}
        self.assertIn("knowledge/guides/framework-vue-nuxt.md", paths)
        self.assertNotIn("knowledge/guides/framework-react-next.md", paths)
        self.assertNotIn("knowledge/guides/creative-scene-selection.md", paths)

    def test_narrow_fix_no_global_reading(self):
        r = self.route(signals=["edge"])
        self.assertEqual(r["read_now"][0]["route"], "edge")
        self.assertIn("verification/tools/audit_surface_edges.mjs", r["mandatory_acceptance_candidates"])
        self.assertNotIn("verification/tools/audit_page_design.mjs", r["mandatory_acceptance_candidates"])

    def test_reject_unknown_and_conflict(self):
        for kw in ({"signals": ["made-up"]}, {"signals": ["layout"], "exclude": ["layout"]}, {"loaded": ["../../foo"]}):
            with self.assertRaises(ValueError):
                self.route(**kw)

    def test_content_driven_broad_routing_and_narrow_scope(self):
        for stage in ("design", "implement", "verify"):
            r = self.route(stage=stage, broad=True)
            self.assertTrue(any(x["route"] == "layout" for x in r["read_now"] + r["pending_reads"]))
        r = self.route(query="大面积卡片容器化，要求内容驱动设计")
        self.assertTrue(any(x["id"] == "layout" for x in r["unconfirmed_hints"]))
        r = self.route(signals=["layout"])
        self.assertIn("verification/tools/audit_regional_composition.mjs", r["mandatory_acceptance_candidates"])
        self.assertEqual(r["read_now"][0]["path"], "knowledge/guides/layout-archetype-selection.md")

    def test_lookup_specialist_and_no_match(self):
        self.assertEqual(lookup("scroll performance")[0]["path"], "knowledge/guides/scroll-performance-evidence.md")
        self.assertEqual(lookup("对话")[0]["route"], "workspace")
        self.assertEqual(lookup("liquid glass")[0]["permission"], "optics")
        self.assertEqual(lookup("unrelatedzz"), [])

    def test_catalog_missing_reference_detected(self):
        db = load_catalog()
        db["routes"][0]["primary"] = "knowledge/guides/nonexistent.md"
        self.assertTrue(any("missing path" in x for x in validate_catalog(db)))


if __name__ == "__main__":
    unittest.main()
