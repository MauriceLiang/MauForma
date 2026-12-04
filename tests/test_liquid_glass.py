"""Guard four-layer glass learning against decorative defaults and false compatibility claims."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "verification/tools"))

from validate_liquid_glass import validate_repository
from search_visual_tech import rank


class LiquidGlassGuideTests(unittest.TestCase):
    def test_repository_integration_complete(self):
        self.assertEqual(validate_repository(), [])

    def test_on_demand_discovery_in_existing_svg_filter_stack(self):
        found = rank("液态玻璃 折射", limit=12)
        self.assertTrue(any(item["id"] == "svg-filter" for item in found), found)

    def test_video_layers_and_optional_blur_are_distinct(self):
        text = (ROOT / "knowledge/guides/liquid-glass-optics.md").read_text("utf-8")
        for word in ("Transmission", "Refraction", "Specular", "Elevation", "Optional background blur"):
            self.assertIn(word, text)
        self.assertIn("Excess blur", text)

    def test_svg_backdrop_not_assumed_cross_browser(self):
        text = (ROOT / "knowledge/guides/liquid-glass-optics.md").read_text("utf-8")
        for token in ("feDisplacementMap", "Safari", "Firefox", "CSS.supports", "WebKit",
                      "NOT TESTED", "SVG Filter", "WebGL"):
            self.assertIn(token, text)

    def test_actual_optical_engine_and_no_legacy_imitation(self):
        demo = (ROOT / "laboratory/examples/glisse-showcase/OpticalCalibration.jsx").read_text("utf-8")
        self.assertIn('from "glisse"', demo)
        self.assertIn("data-glisse-backdrop", demo)
        self.assertIn("data-glisse-refraction", demo)
        self.assertFalse((ROOT / "resources/data/liquid-glass-layer-lab.html").exists())
        self.assertFalse((ROOT / "tests/liquid_glass_browser_smoke.mjs").exists())
        review = (ROOT / "tests/glisse_showcase_browser_smoke.mjs").read_text("utf-8")
        self.assertIn("DEMO_ONLY", review)

    def test_core_is_task_routed_not_default_theme(self):
        skill = (ROOT / "SKILL.md").read_text("utf-8")
        self.assertIn("liquid glass", skill.casefold())
        self.assertIn("explicitly requested or inherited from a confirmed design brief", skill.casefold())
        self.assertIn("knowledge/guides/liquid-glass-optics.md", skill)


if __name__ == "__main__":
    unittest.main()
