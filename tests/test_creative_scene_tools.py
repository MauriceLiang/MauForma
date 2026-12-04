import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
ROOT=Path(__file__).resolve().parents[1]
def load(name):
    spec=importlib.util.spec_from_file_location(name,ROOT/"verification/tools"/(name+".py"))
    m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
class CreativeToolsTests(unittest.TestCase):
    def test_catalog_and_matching(self):
        rows=json.loads((ROOT/"resources/data/creative-scene-catalog.json").read_text())["cases"]
        self.assertEqual(len(rows),9)
        self.assertEqual(len({x["id"] for x in rows}),9)
        for x in rows:self.assertTrue((ROOT/x["path"]).is_file())
        search=load("search_creative_scenes").search
        self.assertEqual(search(interaction="scroll-frame-sequence")[0]["id"],"cinematic-product")
        self.assertEqual(search(query="弹性")[0]["id"],"elastic-interaction")
        self.assertEqual(search(mode="Operate"),[])
        self.assertEqual(search(interaction="scroll-frame-sequence",max_cost="low"),[])
    def test_source_export(self):
        export=load("export_source_handoff").export
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            content=b"const a = 1;\n"
            (root/"a.js").write_bytes(content)
            out=export(root,["a.js"])
            self.assertIn(hashlib.sha256(content).hexdigest(),out)
            self.assertIn("const a = 1;",out)
            for name in ["../a.js",".env","/etc/passwd"]:
                with self.assertRaises(ValueError):export(root,[name])
            (root/"secret.js").write_text("private")
            with self.assertRaises(ValueError):export(root,["secret.js"])
            (root/"link.js").symlink_to(root/"a.js")
            with self.assertRaises(ValueError):export(root,["link.js"])
    def test_measured_provenance(self):
        data=json.loads((ROOT/"resources/data/measured-design-heuristics.json").read_text())
        self.assertEqual(data["sample"]["total"],317)
        self.assertIn("not-independently",data["status"])
