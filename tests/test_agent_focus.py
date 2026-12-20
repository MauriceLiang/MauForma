"""The active agent chooses addresses. The engine owns scope and evidence."""
import json
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

import graph
from agent_focus import focus_map, review_routes, route_focus
from automatic import automatic_brief
from topic_search import TopicIndex


class AgentFocusTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lines = {}
        cls.graph = graph.compile_graph(guide_lines=cls.lines)
        cls.topics = TopicIndex(cls.graph)
        cls.codes = {}
        cls.directories = []
        for code, key, direct, _ in focus_map(cls.graph):
            if direct:
                cls.codes.setdefault(key, []).append(code)
            else:
                cls.directories.append(code)

    def brief(self, query, routes, budget=4096):
        out = route_focus(self.graph, query, {"permissions": []}, routes, self.lines)
        result = automatic_brief(out, self.graph, self.lines, self.topics, budget)
        review_routes(result)
        return result

    def test_compact_index_preserves_addresses_and_eligible_sizes(self):
        entries = list(focus_map(self.graph, lines=self.lines, compact=True))
        self.assertTrue(entries)
        self.assertTrue(all(not row[2] for row in entries))
        keys = [row[0] for row in entries]
        short = list(focus_map(self.graph, keys, self.lines, compact=True))
        long = list(focus_map(self.graph, keys, self.lines))
        self.assertEqual([(k, o, v.split()[0]) for k, o, _, v in short],
                         [(k, o, v.split()[0]) for k, o, _, v in long])
        self.assertTrue(all("\n" not in v for _, _, _, v in short))

    def test_cross_language_without_lexical_evidence(self):
        owner = "guide.durable-work"
        codes = self.codes[owner][:2]
        result = self.brief("甲乙，丙丁", [(",".join(codes), "甲乙")])
        self.assertEqual(result["unassigned_text"], ["，丙丁"])
        self.assertFalse(result["needs_review"])
        self.assertEqual(len(result["suggestions"]), 1)
        self.assertEqual({row["section"] for row in result["reading"]},
                         {g["section"] for g in result["goals"]})
        self.assertTrue(all(g["served"] for g in result["goals"]))
        for item in result["reading"]:
            start = int(item["source"].split("#L")[1]) - 1
            text = item["text"].splitlines()
            self.assertEqual(text, self.lines[owner][start:start + len(text)])

    def test_closed_catalog_and_quotes(self):
        for code, quote in [("wrong", "x"), (self.directories[0], "x"),
                            (next(iter(self.codes.values()))[0], "other")]:
            with self.assertRaises(ValueError):
                self.brief("x", [(code, quote)])
        expanded = list(focus_map(self.graph, self.directories[:1]))
        self.assertTrue(expanded)
        self.assertTrue(all(direct for _, _, direct, _ in expanded))

    def test_related_passages_use_spare_space_only(self):
        choices = self.codes["guide.durable-work"]
        query = "offline drafts and conflict resolution"
        routes = [(choices[0], "offline drafts")]
        full = self.brief(query, routes)
        direct = [r for r in full["reading"] if not r.get("supporting")]
        extra = [r for r in full["reading"] if r.get("supporting")]
        self.assertEqual(len(extra), 1)
        self.assertNotEqual(extra[0]["section"], direct[0]["section"])
        budget = sum(len(r["text"].encode()) for r in direct)
        limited = self.brief(query, routes, budget)
        self.assertEqual(limited["reading"], direct)
        self.assertEqual(limited["needs_review"], full["needs_review"])
        self.assertEqual(limited["unassigned_text"], full["unassigned_text"])

    def test_map_size_matches_complete_eligible_prose(self):
        code = self.codes["guide.durable-work"][0]
        _, _, _, summary = next(row for row in focus_map(self.graph, [code], self.lines)
                                if row[0] == code)
        brief = self.brief("甲乙", [(code, "甲乙")])
        self.assertEqual(summary.split()[0], f"{brief['text_bytes']}B")

    def test_expanded_lines_round_trip_and_share_one_copy(self):
        owner = "guide.durable-work"
        code = self.codes[owner][1]
        label = next(row[3] for row in focus_map(self.graph, [code], self.lines) if row[0] == code)
        first, second = label.splitlines()[1:3]
        pin, size, _ = second.split(maxsplit=2)
        n = int(pin[1:])
        budget = int(size[:-1])
        result = self.brief("a b", [(code + pin, "a"), (code + pin, "b")], budget)
        self.assertEqual(result["text_bytes"], budget)
        self.assertEqual(len(result["reading"]), 1)
        self.assertEqual(result["reading"][0]["text"], self.lines[owner][n-1] + "\n")
        self.assertFalse(result["needs_review"])
        routes = [(code + pin + "," + code + first.split()[0], "a")]
        partial = self.brief("a", routes, budget)
        self.assertEqual(partial["needs_review"], [2])
        self.assertEqual(partial["goals"][0]["requested_line"], n)
        self.assertFalse(self.brief("a", routes)["needs_review"])

    def test_pin_must_be_direct_prose_in_its_chapter(self):
        code = self.codes["guide.durable-work"][0]
        for suffix in ["@1", "@", "@0", "@-1", "@1@1", "@9999999"]:
            with self.subTest(suffix=suffix), self.assertRaises(ValueError):
                self.brief("a", [(code + suffix, "a")])

    def test_absent_evidence_is_not_a_hit(self):
        query = "first second third fourth gap"
        codes = [choices[0] for choices in list(self.codes.values())[:4]]
        result = self.brief(query, list(zip(codes + ["?"], query.split())), 1)
        self.assertEqual(len(result["suggestions"]), 3)
        self.assertEqual(result["goals"][3]["status"], "deferred")
        self.assertEqual(result["needs_review"], [1, 2, 3, 4, 5])
        self.assertFalse(result["reading"])

    def test_denied_and_refused_routes_never_supply_text(self):
        owner = "guide.durable-work"
        code = self.codes[owner][0]
        with patch.dict(self.graph["nodes"][owner], permission="unavailable"):
            result = self.brief("help", [(code, "help")])
            self.assertFalse(result["reading"])
            self.assertEqual(result["goals"][0]["status"], "incompatible")
        result = self.brief("No glass; fix the layout", [(code, "No glass")])
        self.assertFalse(result["reading"])
        self.assertEqual(result["needs_review"], [1])

    def test_compound_prioritizes_independent_routes_with_one_shared_budget(self):
        codes = [chapters[0] for chapters in list(self.codes.values())[:5]]
        query = "alpha beta gamma delta"
        routes = list(zip(codes, query.split()))
        routes[0] = (codes[0] + "," + codes[4], "alpha")
        out = route_focus(self.graph, query, {"permissions": []}, routes, self.lines, compound=True)
        self.assertEqual([g["outcome"] for g in out["goals"]], [1, 2, 3, 4, 1])
        self.assertEqual(list(map(len, out["batches"])), [3, 1])
        self.assertEqual(out["goals"][-1]["status"], "deferred")
        brief = automatic_brief(out, self.graph, self.lines, self.topics, 512)
        review_routes(brief)
        self.assertLessEqual(sum(len(row["text"].encode()) for row in brief["reading"]), 512)
        self.assertIn(1, brief["review_outcomes"])
        self.assertEqual([r["quote"] for r in brief["evidence_by_outcome"]], query.split())
        self.assertIn(5, brief["evidence_by_outcome"][0]["unavailable"])
        for evidence in brief["evidence_by_outcome"]:
            for i in evidence["reading_indices"]:
                row = brief["reading"][i]
                self.assertFalse(row.get("supporting"))
                self.assertTrue(any(g["outcome"] == evidence["outcome"] and g["served"]
                                    and (row["id"], row["section"]) == (g["id"], g["section"])
                                    for g in brief["goals"]))
        self.assertEqual(brief["review_outcomes"], sorted({g["outcome"] for g in brief["goals"]
                                                          if not g["served"]}))

    def test_compound_repeated_or_unassigned_spans_cannot_expand_scope(self):
        codes = [chapters[0] for chapters in list(self.codes.values())[:5]]
        routes = [(code, "x") for code in codes] + [("?", word) for word in "abcd"]
        out = route_focus(self.graph, "x a b c d", {}, routes, self.lines, compound=True)
        self.assertEqual(len(out["suggestions"]), 3)
        self.assertEqual(out["goals"][-1]["status"], "unassigned")

    def test_cli_route_is_independent_of_other_selectors(self):
        code = self.codes["guide.durable-work"][0]
        cmd = [sys.executable, "-B", ROOT / "engine/mauforma.py", "search-sections",
               "offline", "--focus", "--route", code, "offline"]
        result = json.loads(subprocess.check_output(cmd + ["--brief"], cwd=ROOT.parent))
        self.assertTrue(result["goals"][0]["served"])
        for args in [[], ["--brief", "--selector-stdio"], ["--brief", "--intent", "other"]]:
            self.assertNotEqual(subprocess.run(cmd + args, capture_output=True).returncode, 0)
