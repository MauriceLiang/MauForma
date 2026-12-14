"""Exercise source-bound reading decisions without relying on evaluation prompts."""
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

import graph
from section_search import build_section_index, focus_sections


class GoalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.graph = graph.compile_graph()
        cls.index = build_section_index(cls.graph)

    def focus(self, query, *goals, **kwargs):
        return focus_sections(self.graph, query, {"permissions": []}, index=self.index, goals=goals, **kwargs)

    def test_distinct_outcomes_share_one_guide_and_keep_different_sections(self):
        key = "read-upload-and-attachments"
        text = "File picker and drag and drop. Add per-file progress. Keep a copy."
        out = self.focus(text, (key, "File picker and drag and drop"), (key, "per-file progress"))
        self.assertEqual(len(out["goals"]), 2)
        self.assertEqual(len({r["id"] for r in out["goals"]}), 1)
        self.assertEqual(len({r["section"] for r in out["goals"]}), 2)
        self.assertIn("Keep a copy", out["unassigned_text"][-1]["text"])
        self.assertEqual([r["id"] for r in out["suggestions"]].count("guide.upload-and-attachments"), 1)
        for r in out["goals"]:
            self.assertEqual(text[slice(*r["span"])], r["quote"])
            self.assertIn(r["section"], {h["id"] for h in self.graph["sections"][r["id"]]})

    def test_unknown_mismatch_and_conflicting_modes(self):
        for goals in [[("invalid", "a")], [("?", "b")], [("?", "")], [["?"]]]:
            with self.assertRaises(ValueError):
                self.focus("a", *goals)
        with self.assertRaises(ValueError):
            self.focus("abc", ("?", "abc"), intents=["other"])

    def test_explicit_choice_cannot_supply_its_own_evidence(self):
        out = self.focus("opaquezzxx and unknown", ("read-live-feedback", "opaquezzxx"), ("?", "unknown"))
        self.assertEqual([g["status"] for g in out["goals"]], ["no-local-evidence", "unassigned"])
        self.assertEqual(out["needs_review"], [1, 2])
        key = "guide.live-feedback"
        self.assertEqual(list(out["chapter_options"]), [key])
        self.assertEqual(out["chapter_options"][key],
                         {s["id"]: s["title"] for s in self.graph["sections"][key] if s["level"] == 2})

    def test_defer_extra_owners_keep_blocked_and_refused_items_visible(self):
        goals = [("read-liquid-glass-optics", "glass"), ("read-direct-manipulation", "drag"),
                 ("read-structured-input", "paste"), ("read-personal-settings", "preferences"),
                 ("read-temporal-interfaces", "deadlines"), ("read-live-feedback", "notifications")]
        with patch.dict(self.graph["nodes"]["guide.direct-manipulation"], permission="external"):
            out = self.focus("No glass; drag, paste, preferences, deadlines, notifications", *goals)
        self.assertEqual([out["goals"][i]["status"] for i in (0, 1, 5)],
                         ["check-exclusion", "incompatible", "deferred"])
        self.assertLessEqual(len(out["suggestions"]), 3)
        self.assertTrue({1, 2, 6}.issubset(out["needs_review"]))
        self.assertNotIn("guide.direct-manipulation", [r["id"] for r in out["suggestions"]])
        for i in (0, 1, 5):
            self.assertNotIn("guide." + goals[i][0].removeprefix("read-"), out["chapter_options"])

    def test_overlapping_spans_and_repeated_quotes(self):
        text = "中英文切换；切换后保留焦点"
        result = self.focus(text, ("?", "中英文切换"), ("?", "切换"))
        self.assertTrue(result["goals"][1]["ambiguous_span"])
        self.assertEqual(result["unassigned_text"][0]["text"], "；切换后保留焦点")
