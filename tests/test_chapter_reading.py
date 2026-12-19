"""Verify scoped chapter reading from a compiled Skill without any model."""
import json
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

import graph
from chapters import chapter_catalog, reading_brief, resolve_chapter
from outcomes import direct_choices
from section_search import build_section_index, focus_sections

OWNER = "guide.upload-and-attachments"
HANDLE = "read-upload-and-attachments"
QUEUE = HANDLE + "#s-manage-the-transfer-queue"


class ChapterReadingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lines = {}
        cls.graph = graph.compile_graph(guide_lines=cls.lines)
        cls.index = build_section_index(cls.graph)

    def focus(self, query, goals):
        return focus_sections(self.graph, query, {"permissions": []}, index=self.index, goals=goals)

    def test_all_catalog_addresses_resolve_within_owner(self):
        choices = list(chapter_catalog(self.graph))
        self.assertEqual(len(dict(choices)), len(choices))
        owners = set()
        for handle, label in choices:
            key, sep, address = handle.partition("#")
            owner = self.graph["retrieval_concepts"][key]["guides"][0]
            owners.add(owner)
            self.assertTrue(label.strip())
            if sep:
                self.assertGreater(resolve_chapter(self.graph, owner, address)["level"], 1)
        self.assertEqual(owners, self.graph["sections"].keys())
        self.assertIn(QUEUE, dict(chapter_catalog(self.graph, [HANDLE])))

    def test_reader_choice_is_distinct_from_search_and_repeated_text_is_shared(self):
        query = "keep my place and report the queue"
        out = self.focus(query, [(QUEUE, "keep my place"), (QUEUE, "report the queue")])
        view = reading_brief(out, self.graph, self.lines)
        self.assertEqual([r["status"] for r in view["goals"]], ["reader-selected"] * 2)
        self.assertEqual(len(view["reading"]), 1)
        self.assertEqual(view["reading"][0]["goals"], [1, 2])
        self.assertTrue(view["reading"][0]["text"].startswith("## Manage the transfer queue"))
        self.assertTrue(view["selection_required"])

    def test_reject_stale_foreign_and_ordinal_chapters(self):
        for address in ("", "section-1", "s-play-at-the-user-s-pace", "../file", "s-missing"):
            with self.subTest(address=address), self.assertRaises(ValueError):
                self.focus("abc", [(HANDLE + "#" + address, "abc")])
        with self.assertRaises(ValueError):
            list(chapter_catalog(self.graph, ["unknown"]))

    def test_permission_and_refusal_precede_reading(self):
        with patch.dict(self.graph["nodes"][OWNER], permission="unavailable"):
            out = self.focus("abc", [(QUEUE, "abc")])
            self.assertEqual(out["goals"][0]["status"], "incompatible")
            self.assertFalse(reading_brief(out, self.graph, self.lines)["reading"])
        denied = self.focus("No glass; abc", [(QUEUE, "No glass"), ("?", "abc")])
        self.assertEqual(denied["needs_review"], [1, 2])
        self.assertFalse(reading_brief(denied, self.graph, self.lines)["reading"])

    def test_budget_and_continuation(self):
        goals = [(key, "text") for key, _ in chapter_catalog(self.graph, [HANDLE])]
        view = reading_brief(self.focus("text", goals), self.graph, self.lines, budget=131)
        self.assertLessEqual(sum(len(r["text"].encode()) for r in view["reading"]), 131)
        self.assertTrue(all(r["truncated"] and r["continue_with"] == [
            "excerpt", OWNER, r["section"]] for r in view["reading"]))

    def test_short_late_chapter_releases_capacity_without_reordering(self):
        graph_data = {"sections": {"g": [
            {"id": "long", "start": 1, "end": 2}, {"id": "short", "start": 3, "end": 4}]}}
        lines = {"g": ["## Long", "测" * 80, "## Short", "ok"]}
        result = {"goals": [{"number": n, "status": "reader-selected", "id": "g",
                             "section": key, "path": "g.md"} for n, key in enumerate(("long", "short"), 1)],
                  "needs_review": [], "unassigned_text": [], "excluded_effects": [], "chapter_options": {}}
        size = len(("\n".join(lines["g"]) + "\n").encode())
        exact = reading_brief(result, graph_data, lines, budget=size)["reading"]
        self.assertEqual([entry["section"] for entry in exact], ["long", "short"])
        self.assertFalse(any(entry["truncated"] for entry in exact))
        tight = reading_brief(result, graph_data, lines, budget=size - 3)["reading"]
        self.assertEqual([entry["truncated"] for entry in tight], [True, False])
        self.assertLessEqual(sum(len(entry["text"].encode()) for entry in tight), size - 3)

    def test_direct_choices_agree_with_full_search_and_defer_exclusions(self):
        goals = [(QUEUE, "files"), ("?", "undo")]
        direct = direct_choices(self.graph, "files and undo", goals, {"permissions": []})
        full = self.focus("files and undo", goals)
        self.assertEqual(reading_brief(direct, self.graph, self.lines),
                         reading_brief(full, self.graph, self.lines))
        self.assertIsNone(direct_choices(self.graph, "No glass; files and undo", goals, {}))
        self.assertIsNone(direct_choices(self.graph, "files", [(HANDLE, "files")], {}))

    def test_cli_from_a_different_directory(self):
        cli = [sys.executable, "-B", str(ROOT / "engine/mauforma.py")]
        response = subprocess.check_output(cli + ["search-sections", "send files", "--focus", "--brief",
                                                 "--goal", QUEUE, "send files"], cwd=ROOT.parent)
        data = json.loads(response)
        self.assertEqual(data["reading"][0]["id"], OWNER)
        self.assertNotIn("suggestions", data)
