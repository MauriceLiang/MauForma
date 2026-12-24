"""Check evidence, intent accounting and permission boundaries independently of benchmarks."""
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

import graph
from relevance import FacetIndex, clauses, cover, separate_effects
from section_search import build_section_index, focus_sections, search_intents, search_sections


class RetrievalCoverageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.graph = graph.compile_graph()
        cls.index = build_section_index(cls.graph)
        cls.task = {"permissions": [], "mode": "Operate", "framework": "react"}

    def focus(self, text, **kwargs):
        return focus_sections(self.graph, text, self.task, index=self.index, **kwargs)

    def test_default_and_focus_share_distinct_candidates_and_index(self):
        query = "Audit keyboard access; labels collide on small screens; remember the active filter."
        with patch("section_search.build_section_index", side_effect=AssertionError):
            result = self.focus(query, explain=True)
            hits = search_sections(self.graph, query, self.task, limit=3, index=self.index)
        ids = [row["id"] for row in result["suggestions"]]
        self.assertEqual(ids, [row["id"] for row in hits])
        self.assertEqual(len(set(ids)), 3)
        self.assertTrue(result["selection_required"])
        scores = [h["ranking"]["selection_score"] for h in result["suggestions"]]
        self.assertEqual(scores, sorted(scores, reverse=True))

    def test_blocked_guide_cannot_use_a_focus_slot(self):
        query = "Restore focus after closing a dropdown"
        key = self.focus(query)["suggestions"][0]["id"]
        node = self.graph["nodes"][key]
        with patch.dict(node, permission="missing"):
            result = self.focus(query)
        self.assertNotIn(key, [row["id"] for row in result["suggestions"]])
        self.assertEqual(self.task["permissions"], [])

    def test_explicit_intents_expose_unknowns_and_preserve_original(self):
        query = "Rework the editor after a disconnect"
        intents = ["preserve unsaved form input", "network recovery", "xzqvopaque"]
        focus = self.focus(query, intents=intents)
        combined = search_intents(self.graph, query, intents, self.task, index=self.index)
        self.assertEqual([r["id"] for r in focus["suggestions"]],
                         [r["id"] for r in combined["combined"][:3]])
        self.assertEqual(focus["query"], query)
        self.assertIn("xzqvopaque", focus["unrepresented"])
        self.assertFalse(focus["proposed_clauses"])
        self.assertEqual([r["query"] for r in combined["intents"]], intents)

    def test_chapter_vocabulary_alone_can_locate_non_root_prose(self):
        owner = "guide.durable-work"
        sid = next(s["id"] for s in self.graph["sections"][owner] if s["level"] > 1)
        marker = "zqxvterm"
        self.assertFalse(self.focus(marker)["suggestions"])
        with patch.object(self.index.topics, "grounded", return_value={(owner, sid): {marker: 1}}):
            hit = self.focus(marker, explain=True)["suggestions"][0]
            self.assertEqual((hit["id"], hit["section"]), (owner, sid))
            self.assertEqual(hit["ranking"]["chapter_terms"], [marker])
            with patch.dict(self.graph["nodes"][owner], permission="blocked"):
                self.assertFalse(self.focus(marker)["suggestions"])

    def test_incidental_chapter_word_cannot_outvote_a_specific_guide(self):
        query = "Restore keyboard focus when returning to the filtered list"
        owners = [row["id"] for row in self.focus(query)["suggestions"]]
        owner = "guide.durable-work"
        self.assertNotIn(owner, owners)
        sid = next(s["id"] for s in self.graph["sections"][owner] if s["level"] > 1)
        with patch.object(self.index.topics, "grounded", return_value={(owner, sid): {"return": 1}}):
            self.assertEqual([h["id"] for h in self.focus(query)["suggestions"]], owners)

    def test_unselected_sibling_cannot_claim_a_coverage_vote(self):
        owner = "guide.durable-work"
        first, second = [s["id"] for s in self.graph["sections"][owner] if s["level"] > 1][:2]
        primary = {(owner, first): {"zzfirst": 1, "zzsecond": 1}}
        both = {**primary, (owner, second): {"zzthird": 1}}
        def rank(anchors):
            with patch.object(self.index.topics, "grounded", return_value=anchors):
                return self.focus("zzfirst zzsecond zzthird", explain=True)["suggestions"][0]
        self.assertEqual(rank(primary), rank(both))

    def test_short_and_late_clauses_are_accounted_for(self):
        parts = "对齐 主题 表单 菜单 图表 布局 焦点 重试 xzqvopaque".split()
        query = "；".join(parts)
        self.assertEqual(clauses(query), parts)
        result = self.focus(query)
        self.assertEqual(len(result["suggestions"]), 3)
        self.assertCountEqual(parts, result["unrepresented"] + [c["clause"] for c in result["coverage"]])
        self.assertIn(parts[-1], result["unrepresented"])
        self.assertEqual(result["unrepresented_reasons"][parts[-1]], "no-match")
        self.assertIn("outside-budget", result["unrepresented_reasons"].values())

    def test_negative_effect_is_neither_a_goal_nor_a_permission(self):
        for guard, positive in [("不要加动效", "保留键盘焦点"), ("No animation", "Fix the popup")]:
            result = self.focus(guard + "; " + positive)
            self.assertEqual(result["excluded_effects"], [guard])
            self.assertEqual(result["suggestions"], self.focus(positive)["suggestions"])
            self.assertEqual(self.focus(guard)["suggestions"], [])
        for protected in ("Don't remove animation", "不要取消动效", "without breaking transitions",
                          "No animation plays after opening", "Don't add steps to the animation",
                          "不要把动画关掉", "without side effects"):
            self.assertEqual(separate_effects(protected), (protected, []))

    def test_evidence_uses_longest_span_and_exact_word_sense(self):
        index = self.index[3]
        self.assertNotIn("movement", index.extract("time"))
        self.assertNotIn("popup", index.extract("selected"))
        self.assertEqual(index.extract("transitions")["movement"], {"transitions"})
        self.assertEqual(index.extract("毛玻璃")["optical"], {"毛玻璃"})
        self.assertNotIn("keyboard", index.extract("screen. reader"))

    def test_politeness_alone_is_not_a_design_request(self):
        self.assertFalse(self.focus("Can you please help me with this?")["suggestions"])

    def test_context_cannot_activate_a_profile(self):
        index = FacetIndex({"sections": {"a": []}, "search_facets": {
            "profiles": {"a": {"primary": ["shape"], "context": ["texture"]}},
            "vocabulary": {"shape": ["polygon"], "texture": ["matte"]}}})
        self.assertFalse(index.evidence("matte")[1])
        self.assertGreater(index.evidence("matte polygon")[1]["a"][0],
                           index.evidence("polygon")[1]["a"][0])

    def test_specialist_needs_independent_evidence(self):
        index = self.index[3]
        guide = "guide.motion-rehearsal-and-evidence"
        self.assertNotIn(guide, index.evidence("capture screenshots")[1])
        self.assertIn(guide, index.evidence("capture transition screenshots")[1])

    def test_new_coverage_outranks_repeated_evidence(self):
        relevance = {"a": 15, "b": 14, "c": 12}
        features = {"a": {"x": 8}, "b": {"x": 8}, "c": {"y": 6}}
        self.assertEqual(cover(relevance, relevance, features, 2), ["a", "c"])

    def test_stale_index_is_rebuilt(self):
        with patch("section_search.build_section_index", return_value=self.index) as build:
            focus_sections(self.graph, "grid", self.task, index=("stale",))
            build.assert_called_once()

    def test_unknown_profile_is_rejected(self):
        original = graph.read
        def read(path):
            result = original(path)
            if path.name == "search-facets.json":
                result["profiles"]["missing.guide"] = {"primary": ["text"], "context": []}
            return result

        with patch.object(graph, "read", read), self.assertRaisesRegex(ValueError, "facet profile"):
            graph.compile_graph()
