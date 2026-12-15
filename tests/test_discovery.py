"""Behavior-based discovery keeps user spans, compatibility and source provenance."""
import json
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
from discovery import discover
from graph import compile_graph
from outcomes import plan_outcomes
from section_search import build_section_index, _rank, tokens


class DiscoveryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lines = {}
        cls.graph = compile_graph(guide_lines=cls.lines)
        cls.index = build_section_index(cls.graph, guide_lines=cls.lines)
        cls.task = {"permissions": []}

    def compare(self, text, needs):
        return discover(self.graph, text, needs, self.task, self.index, self.lines)

    def test_per_need_choices_are_distinct_bounded_readable_and_order_independent(self):
        query = "切换到别的页别清空勾选，传到一半断了可以接着来，保留当前主题"
        needs = [("别清空勾选", "preserve selected records across pagination"),
                 ("传到一半断了", "resume interrupted file transfers")]
        result = self.compare(query, needs)
        self.assertTrue(result["selection_required"])
        self.assertIn("保留当前主题", result["unassigned_text"][-1])
        owners = []
        for n, row in enumerate(result["needs"]):
            self.assertEqual(row["quote"], needs[n][0])
            self.assertEqual(row["choices"], self.compare(query, [needs[n]])["needs"][0]["choices"])
            self.assertLessEqual(len(row["choices"]), 3)
            owners.append(set())
            for hit in row["choices"]:
                _, (goal,), _ = plan_outcomes(self.graph, query, [(hit["key"], row["quote"])], self.task, set())
                self.assertEqual(goal["status"], "reader-selected")
                path, line = hit["source"].rsplit("#L", 1)
                self.assertEqual(path, goal["path"])
                self.assertTrue(goal["start"] < int(line) <= goal["end"])
                self.assertTrue(hit["text"])
                self.assertIn(hit["text"], self.lines[goal["id"]][int(line) - 1])
                self.assertLessEqual(len(hit["text"].encode()), 256)
                owners[-1].add(goal["id"])
            self.assertEqual(len(owners[-1]), len(row["choices"]))
        self.assertIn("guide.collection-operations", owners[0])
        self.assertIn("guide.durable-work", owners[1])

    def test_refusal_ambiguous_and_unknown_spans(self):
        result = self.compare("No glass; update files and files",
                              [("No glass", "liquid glass"), ("files", "file transfer queue")])
        self.assertTrue(result["excluded_effects"])
        self.assertEqual([x["status"] for x in result["needs"]], ["check-exclusion", "ambiguous-span"])
        self.assertFalse(any(x["choices"] for x in result["needs"]))
        for invalid in [[], [("abc", "file")], [("a", " ")], [("a", "x" * 241)],
                        [("a", "no glass")], [("a", "file")] * 4]:
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                self.compare("a", invalid)
        empty = self.compare("qqqqq", [("qqqqq", "zzzzz")])
        self.assertEqual(empty["needs"][0]["status"], "unassigned")

    def test_a_paraphrase_cannot_grant_permission_or_reopen_refusal(self):
        with patch.dict(self.graph["nodes"]["guide.upload-and-attachments"], permission="unavailable"):
            choices = self.compare("send files", [("files", "upload transfer queue")])["needs"][0]["choices"]
            self.assertFalse(any(c["key"].startswith("read-upload-and-attachments#") for c in choices))
        result = self.compare("No glass; polish tabs", [("polish tabs", "liquid glass optical refraction")])
        self.assertFalse(any("liquid-glass-optics" in c["key"] for c in result["needs"][0]["choices"]))

    def test_decision_heading_belongs_to_the_actual_chapter(self):
        handle = "read-upload-and-attachments"
        label = "manage transfer queue"
        purpose = tokens(label)
        with patch.dict(self.graph["retrieval_concepts"][handle], purpose=label):
            hits, _ = _rank(self.graph, "upload file transfer queue attachment", self.task, self.index,
                            decisions=[handle], explain=True)
        scores = []
        for hit in hits:
            if hit["id"] != "guide.upload-and-attachments":
                continue
            expected = min(9, 3 * len(tokens(hit["title"]) & purpose))
            self.assertEqual(hit["ranking"]["decision_heading"], expected)
            scores.append(expected)
        self.assertGreater(len(set(scores)), 1)

    def test_cli_modes(self):
        cmd = [sys.executable, "-B", str(ROOT / "engine/mauforma.py"), "search-sections",
               "keep edits", "--need", "edits", "preserve local drafts"]
        output = json.loads(subprocess.check_output(cmd + ["--focus"], cwd=ROOT.parent))
        self.assertEqual(len(output["needs"]), 1)
        for suffix in [[], ["--focus", "--goal", "?", "edits"], ["--focus", "--explain"]]:
            self.assertNotEqual(subprocess.run(cmd + suffix, capture_output=True).returncode, 0)
