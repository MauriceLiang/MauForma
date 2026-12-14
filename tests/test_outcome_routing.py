"""Behavioral checks for structured choices, chapter evidence and set ranking."""
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
sys.path.insert(0, str(ROOT / "verification/evaluation"))

import graph
from decision_stability import compare
from relevance import rerank
from section_search import build_section_index, focus_sections


class OutcomeRoutingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.graph = graph.compile_graph()
        cls.index = build_section_index(cls.graph)

    def test_each_guide_has_one_manual_handle_and_none_trigger_on_text(self):
        manual = [entry["guides"][0] for entry in self.graph["retrieval_concepts"].values()
                  if entry.get("manual")]
        self.assertCountEqual(manual, self.graph["sections"].keys())
        for entry in self.index.concepts.entries.values():
            self.assertFalse(entry.get("manual"))

    def test_specific_chapter_evidence_is_addressable(self):
        key = "guide.entry-and-commit"
        for text, section in [("recurring events in different time zones", "s-make-time-and-identity-explicit"),
                              ("候补排队，预约名额冲突", "s-handle-changing-availability")]:
            result = focus_sections(self.graph, text, {"permissions": []}, index=self.index,
                                    decisions=["read-entry-and-commit"])
            self.assertEqual(result["suggestions"][0]["id"], key)
            self.assertEqual(result["suggestions"][0]["section"], section)

    def test_unknown_chapter_rejected_at_compile_time(self):
        original = graph.read

        def read(path):
            obj = original(path)
            if path.name == "guide-topics.json":
                obj["guide.entry-and-commit"][0][-1] = "s-missing"
            return obj

        with patch.object(graph, "read", read), self.assertRaisesRegex(ValueError, "topic pair"):
            graph.compile_graph()

    def test_refused_effect_cannot_be_restored_by_alternate_key(self):
        key = "read-liquid-glass-optics"
        out = focus_sections(self.graph, "No glass; fix contrast", {"permissions": ["optics"]},
                             decisions=[key], index=self.index)
        self.assertIsNone(out["decisions"][key])
        self.assertNotIn("guide.liquid-glass-optics", [r["id"] for r in out["suggestions"]])

    def test_joint_coverage_can_replace_a_greedy_winner(self):
        scores = {"broad": 1, "left": 2, "right": 2}
        support = {"broad": {"a": 8, "b": 8}, "left": {"a": 8, "c": 6},
                   "right": {"b": 8, "d": 6}}
        self.assertEqual(rerank(scores, scores, support, 2), ["left", "right"])
        self.assertEqual(rerank(scores, scores, support, 2, preferred=["broad"])[0], "broad")

    def test_stability_is_blind_and_invariant_to_run_order(self):
        runs = [{"q": ["b", "a"]}, {"q": ["a", "b"]}, {"q": ["b", "c"]}]
        stats, consensus = compare(runs)
        self.assertEqual(consensus, {"q": ["b", "a"]})
        self.assertEqual((stats, consensus), compare(runs[::-1]))
        self.assertEqual(stats["same_first"], 0)
        self.assertEqual(compare([{"q": []}, {"q": ["a"]}])[1], {"q": []})
        with self.assertRaises(ValueError):
            compare([{"q": []}, {"p": []}])
        with self.assertRaises(ValueError):
            compare([{"q": ["a", "a"]}, {"q": []}])
