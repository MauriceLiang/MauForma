"""Project homepage boundaries; runtime guidance remains in SKILL/references."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "verification/tools"))
from validate_skill_hygiene import validate_entrypoint


class ReadmeEditorialTests(unittest.TestCase):
    def test_bilingual_homepages(self):
        for name in ("README.md", "README.zh-CN.md"):
            body = (ROOT / name).read_text("utf-8")
            self.assertEqual(validate_entrypoint(name, body), [])
            for path in ("SKILL.md", "ACKNOWLEDGMENTS.md", "knowledge/guides/reference-routing.md", "laboratory/examples/design-studies/README.md"):
                self.assertIn(path, body)
                self.assertTrue((ROOT / path).is_file())

    def test_progress_sections_rejected(self):
        for name, heading in (("README.md", "## Development progress"), ("README.zh-CN.md", "## 更新日志")):
            body = (ROOT / name).read_text("utf-8")
            self.assertTrue(any("move progress" in e for e in validate_entrypoint(name, body+"\n"+heading+"\n")))

    def test_excessive_homepage_rejected(self):
        body = (ROOT / "README.md").read_text("utf-8")
        self.assertTrue(any("editorial budget" in e for e in validate_entrypoint("README.md", body+"\n"+("Additional detail.\n"*120))))
