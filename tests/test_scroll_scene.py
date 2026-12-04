from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]

class ScrollSceneTests(unittest.TestCase):
    def test_routing_and_licensed_scope(self):
        skill = (ROOT / "SKILL.md").read_text("utf-8")
        guide = (ROOT / "knowledge/guides/scroll-scene-design.md").read_text("utf-8")
        self.assertIn("knowledge/guides/scroll-scene-design.md", skill)
        for p in ("engine", "film", "layers", "drawn", "reel", "type", "reveals", "video-hero"):
            self.assertTrue((ROOT / f"knowledge/guides/scroll-patterns/{p}.md").is_file())
            self.assertIn(f"scroll-patterns/{p}.md", guide)
        self.assertIn("Ordinary Operate / Read", guide)
        self.assertIn("never infer motion smoothness", guide)
        self.assertIn("MIT License", (ROOT / "resources/references/scroll-patterns-mit-license.txt").read_text("utf-8"))
        self.assertIn("commercial templates", guide)
        self.assertIn("scrollshot_browser_smoke.mjs", (ROOT / ".github/workflows/skill-quality.yml").read_text("utf-8"))

if __name__ == "__main__":
    unittest.main()
