import json
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
class LaboratoryCatalogTests(unittest.TestCase):
    def test_inventory_and_scope(self):
        db=json.loads((ROOT/"laboratory/catalog.json").read_text("utf-8"))
        rows=db["entries"];self.assertEqual(len({r["id"] for r in rows}),len(rows))
        for row in rows:
            p=ROOT/row["path"];self.assertTrue(p.is_file(),row)
            self.assertTrue(p.resolve().is_relative_to(ROOT.resolve()))
            self.assertNotIn("liquid-glass-layer-lab",row["path"])
            self.assertNotEqual(row["status"],"curated")
        expected={p.relative_to(ROOT).as_posix() for p in (ROOT/"laboratory/diagnostics").glob("*.html") if not p.name.endswith(".template.html")}
        self.assertTrue(expected<={r["path"] for r in rows})
        self.assertFalse(list((ROOT/"resources/data").glob("*.html")))
        self.assertTrue((ROOT/"resources/templates/preview.template.html").is_file())
        self.assertTrue(all(p.suffix==".json" and not p.name.endswith((".schema.json",".example.json")) for p in (ROOT/"resources/data").iterdir() if p.is_file()))
        policy=json.loads((ROOT/"resources/layout-policy.json").read_text("utf-8"))
        self.assertEqual(len({x["path"] for x in policy["ownership"]}),len(policy["ownership"]))
        for path in policy["typed_resources"].values():self.assertTrue((ROOT/path).is_file(),path)
        self.assertTrue((ROOT/"laboratory/fixtures/continuity-graph.example.json").is_file())
        self.assertTrue(expected)
        self.assertEqual([r["id"] for r in rows if r["launch"]=="vite"],["glisse"])
