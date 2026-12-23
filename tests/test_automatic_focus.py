"""Automatic reading must preserve constraints and provide inspectable sources."""
import json
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

import graph
from automatic import automatic_brief
from section_search import build_section_index, focus_sections
from selector import selector_focus


class AutomaticFocusTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lines = {}
        cls.graph = graph.compile_graph(guide_lines=cls.lines)
        cls.index = build_section_index(cls.graph, guide_lines=cls.lines)
        cls.task = {"permissions": []}

    def test_natural_motion_chapters(self):
        cases = {
            "press-rhythm-and-visual-weight": ["开关动效生硬", "面板太飘了", "stiff switch press"],
            "stagger-and-follow-through": ["切歌时背景慢半拍", "列表错峰出现", "stagger list entrances"],
            "limit-overshoot": ["回弹像果冻感", "jelly bounce"],
            "keep-the-thumb-under-the-pointer": ["滑块拖着不跟手", "slider thumb lags behind the finger"],
        }
        for chapter, queries in cases.items():
            for query in queries:
                with self.subTest(query=query):
                    focus = focus_sections(self.graph, query, self.task, index=self.index)
                    brief = automatic_brief(focus, self.graph, self.lines, self.index.topics)
                    self.assertEqual(brief["suggestions"][0]["section"], "s-" + chapter)
                    self.assertLessEqual(brief["text_bytes"], 4096)

    def assert_sources(self, brief, budget):
        owners = {s["id"] for s in brief["suggestions"]}
        self.assertLessEqual(len(owners), 3)
        self.assertTrue(brief["selection_required"])
        self.assertEqual(brief["text_bytes"], sum(len(t["text"].encode()) for t in brief["reading"]))
        self.assertLessEqual(brief["text_bytes"], budget)
        visited = set()
        for row in brief["reading"]:
            key = row["id"]
            self.assertIn(key, owners)
            path, offset = row["source"].rsplit("#L", 1)
            self.assertEqual(path, self.graph["nodes"][key]["path"])
            chapter = next(s for s in self.graph["sections"][key] if s["id"] == row["section"])
            self.assertGreater(chapter["level"], 1)
            self.assertTrue(row["text"].endswith("\n"))
            for n, text in enumerate(row["text"].splitlines(), int(offset)):
                self.assertNotIn((key, n), visited)
                visited.add((key, n))
                self.assertTrue(chapter["start"] < n <= chapter["direct_end"])
                self.assertEqual(text, self.lines[key][n-1])
        self.assertEqual(owners - {k for k, _ in visited}, set(brief["without_excerpt"]))

    def test_budget_and_exact_lines(self):
        query = "Drop attachments into the editor. 断网时保留草稿。"
        focus = focus_sections(self.graph, query, self.task, index=self.index)
        for budget in [0, 12, 730, 4096]:
            brief = automatic_brief(focus, self.graph, self.lines, self.index.topics, budget)
            self.assert_sources(brief, budget)
        self.assertTrue(brief["reading"])
        self.assertNotIn("goals", brief)
        self.assertNotIn("reading", focus)

    def test_unknown_or_excluded_input_does_not_fabricate_evidence(self):
        for query in ["xxqrzblueqq", "No animation"]:
            raw = focus_sections(self.graph, query, self.task, index=self.index)
            self.assertFalse(automatic_brief(raw, self.graph, self.lines, self.index.topics)["reading"])
        reader = Mock()
        result = selector_focus(self.graph, "No animation", self.task, self.index, reader)
        reader.assert_not_called()
        self.assertFalse(result["suggestions"])

    def test_vocabulary_must_reference_real_chapters(self):
        original = graph.read

        def read(path):
            if path.name == "chapter-vocabulary.json":
                return {"guide.durable-work": {"unknown": "draft"}}
            return original(path)

        with patch.object(graph, "read", read), self.assertRaisesRegex(ValueError, "chapter vocabulary"):
            graph.compile_graph()

    def test_selection_cannot_invent_addresses_or_expand_authority(self):
        for bad in [[0], [-1], [True], ["1"], [1.5], [99999], [1]*7, {"id": 1}]:
            with self.assertRaises(ValueError):
                selector_focus(self.graph, "edit", self.task, self.index, lambda *_: bad)

        def reader(instruction, request):
            self.assertNotIn("liquid-glass-optics |", instruction)
            self.assertNotIn("durable-work |", instruction)
            self.assertNotIn("No glass", request)
            return []
        with patch.dict(self.graph["nodes"]["guide.durable-work"], permission="unavailable"):
            selector_focus(self.graph, "No glass; preserve drafts", self.task, self.index, reader)
        self.assertFalse(self.task["permissions"])

    def test_multichapter_selector_and_capacity(self):
        def reader(instruction, _):
            rows = instruction.splitlines()
            result = []
            for name in ("durable-work", "upload-and-attachments", "live-feedback", "personal-settings"):
                numbers = [int(t.split()[0]) for t in rows if f" {name} |" in t]
                result += numbers[:2 if not result else 1]
            return result
        result = selector_focus(self.graph, "keep changes", self.task, self.index, reader)
        self.assertEqual(len(result["suggestions"]), 3)
        self.assertTrue(result["selector_review"])
        self.assertTrue(result["suggestions"][0]["related_sections"])
        self.assert_sources(automatic_brief(result, self.graph, self.lines, self.index.topics), 4096)

    def test_cli_supports_raw_input_and_rejects_bad_reader_output(self):
        cmd = [sys.executable, "-B", ROOT / "engine/mauforma.py", "search-sections", "save a draft",
               "--focus", "--brief"]
        brief = json.loads(subprocess.check_output(cmd, cwd=ROOT.parent))
        self.assert_sources(brief, 4096)
        cmd.append("--selector-stdio")
        lines = subprocess.check_output(cmd, input=b"[1]\n[1]\n").splitlines()
        self.assertEqual(len(lines), 3)
        self.assert_sources(json.loads(lines[-1]), 4096)
        for reply in [b"{}", b"null\n", b"[0]\n", b"[1]\n"]:
            self.assertNotEqual(subprocess.run(cmd, input=reply, capture_output=True).returncode, 0)
