"""Advisory contrasts are grounded in compatible chapter text and stay bounded."""
import json
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

import graph
from chapters import reading_brief
from evidence import contrast, mark_partial, project_checks, _windows
from outcomes import direct_choices

OWNER = "guide.upload-and-attachments"
BASE = "read-upload-and-attachments#"
QUEUE = BASE + "s-manage-the-transfer-queue"
PICKER = BASE + "s-choose-and-inspect-files"
CUE = "retry unresolved transfers verify resumable offsets"


class EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lines = {}
        cls.graph = graph.compile_graph(guide_lines=cls.lines)
        cls.task = {"permissions": []}

    def brief(self, *goals):
        query = " / ".join(quote for _, quote in goals)
        out = direct_choices(self.graph, query, goals, self.task)
        return reading_brief(out, self.graph, self.lines)

    def compare(self, brief, *cues):
        return contrast(brief, self.graph, self.lines, self.task, cues)

    def test_same_excerpt_different_outcomes(self):
        brief = self.brief((PICKER, "文件格式"), (PICKER, "没传完的怎么办"))
        self.compare(brief, ("1", "file count size format limits"), ("2", CUE))
        self.assertEqual(brief["needs_review"], [2])
        self.assertEqual(len(brief["reading"]), 1)
        goal = brief["goals"][1]
        self.assertEqual(goal["section"], PICKER.split("#")[1])
        choices = goal["comparison"]["alternatives"]
        self.assertEqual(choices[0]["key"], QUEUE)
        self.assertLessEqual(len(choices), 2)
        for choice in choices:
            path, line = choice["source"].rsplit("#L", 1)
            self.assertIn(choice["text"], (ROOT / path).read_text().splitlines()[int(line) - 1])
            self.assertLessEqual(len(choice["text"].encode()), 256)

    def test_missing_evidence_keeps_original_and_unknown_open(self):
        brief = self.brief((QUEUE, "alpha"), ("?", "beta"))
        self.compare(brief, ("1", "zzzzzzzz"), ("2", CUE))
        first, second = brief["goals"]
        self.assertEqual(first["comparison"], {"local_terms": 0, "alternatives": []})
        self.assertEqual(second["comparison"]["alternatives"][0]["key"], QUEUE)
        self.assertEqual(second["status"], "unassigned")
        self.assertEqual(brief["needs_review"], [1, 2])

    def test_permissions_and_ambiguity_cannot_be_bypassed(self):
        with patch.dict(self.graph["nodes"][OWNER], permission="unavailable"):
            brief = self.brief((QUEUE, "file"), ("?", "resume"))
            self.compare(brief, ("1", CUE), ("2", CUE))
            self.assertNotIn("comparison", brief["goals"][0])
            for alt in brief["goals"][1]["comparison"]["alternatives"]:
                self.assertFalse(alt["key"].startswith(BASE))
        repeated = self.brief((QUEUE, "transfer"), (QUEUE, "transfer"))
        self.compare(repeated, ("1", CUE))
        self.assertNotIn("comparison", repeated["goals"][0])

    def test_invalid_cues(self):
        for cues in [[("0", CUE)], [("1", CUE)] * 2, [("1", " ")], [("1", "a" * 241)],
                     [("1", "no glass")], [(str(i), CUE) for i in range(1, 5)]]:
            with self.subTest(cues=cues), self.assertRaises(ValueError):
                self.compare(self.brief((QUEUE, "upload")), *cues)

    def test_use_all_visible_prose_but_ignore_titles_and_examples(self):
        brief = self.brief((PICKER, "files"), (PICKER, "preview"))
        brief["reading"][0]["text"] = (
            "## Heading placeholder\nSelect files. Limit count.\n```text\nhidden demo\n```\n")
        self.compare(brief, ("1", "files count"), ("2", "heading placeholder hidden demo"))
        self.assertEqual([r["comparison"]["local_terms"] for r in brief["goals"]], [2, 0])
        self.assertEqual(brief["needs_review"], [2])

    def test_partial_keeps_only_the_named_outcome_open(self):
        brief = self.brief((QUEUE, "progress"), (QUEUE, "retry"))
        mark_partial(brief, [2])
        self.compare(brief, ("2", CUE))
        self.assertEqual(brief["needs_review"], [2])
        self.assertEqual(brief["reading"][0]["goals"], [1, 2])
        self.assertNotIn("partial", brief["goals"][0])
        self.assertTrue(brief["goals"][1]["partial"])
        for n in [0, -1, 1, 2]:
            with self.assertRaises(ValueError):
                mark_partial(self.brief(("?", "gap")), [n])

    def test_partial_cli_does_not_change_selection(self):
        cmd = [sys.executable, "-B", str(ROOT / "engine/mauforma.py"),
               "search-sections", "send files", "--focus", "--brief", "--goal", QUEUE, "files"]
        before = json.loads(subprocess.check_output(cmd))
        after = json.loads(subprocess.check_output(cmd + ["--partial", "1"]))
        self.assertNotIn("project_checks", before)
        self.assertEqual(after["project_checks"]["goals"], [1])
        self.assertEqual(before["reading"], after["reading"])
        self.assertEqual(after["needs_review"], [1])
        self.assertEqual(after["goals"], [dict(before["goals"][0], partial=True)])

    def test_project_checks_only_route_open_goals(self):
        statuses = ["unassigned", "weak-evidence", "no-local-evidence", "located",
                    "incompatible", "check-exclusion", "deferred", "unassigned"]
        brief = {"goals": [{"number": n, "status": status} for n, status in enumerate(statuses, 1)]}
        brief["goals"][-1]["ambiguous_span"] = True
        project_checks(brief)
        checks = brief["project_checks"]
        self.assertEqual(checks["goals"], [1, 2, 3])
        path, anchor = checks["source"].split("#")
        self.assertIn("## " + anchor.replace("-", " "), (ROOT / path).read_text().lower())

    def test_utf8_windows(self):
        line = "测试🙂" * 100 + " end of line"
        spans = list(_windows(line))
        self.assertTrue(all(s in line and len(s.encode()) <= 256 for s in spans))
        self.assertTrue(spans[-1].endswith("end of line"))

    def test_cli_with_exclusion_and_cross_guide_cue(self):
        cmd = [sys.executable, "-B", str(ROOT / "engine/mauforma.py"),
               "search-sections", "No glass; fix uploads", "--focus", "--brief",
               "--goal", PICKER, "fix uploads", "--goal", "?", "No glass",
               "--cue", "1", "optical liquid glass refraction", "--cue", "2", CUE]
        data = json.loads(subprocess.check_output(cmd, cwd=ROOT.parent))
        self.assertTrue(data["excluded_effects"])
        self.assertEqual(data["goals"][0]["comparison"]["alternatives"], [])
        self.assertNotIn("comparison", data["goals"][1])
