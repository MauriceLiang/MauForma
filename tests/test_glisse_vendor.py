import sys, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from validate_glisse_vendor import validate
from route_references import plan
class GlisseVendorTests(unittest.TestCase):
    def test_exact_sources(self):
        self.assertEqual(validate(),[])
    def test_optics_routing_keeps_permission(self):
        blocked=plan(stage="design",intent="polish",signals=["optics"])
        self.assertFalse(any(x["path"]=="references/glisse-component-reference.md" for x in blocked["read_now"]))
        allowed=plan(stage="design",intent="polish",signals=["optics"],allowed=["optics"])
        self.assertIn("references/glisse-component-reference.md",[x["path"] for x in allowed["read_now"]])
    def test_no_extra_active_skill(self):
        self.assertFalse(any((ROOT/"vendor/glisse").rglob("SKILL.md")))
