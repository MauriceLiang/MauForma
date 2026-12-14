"""Measure offline guide ranking and resource eligibility on fixed bilingual tasks."""
import argparse
import json
import hashlib
import sys
from math import ceil, sqrt
from pathlib import Path
from statistics import mean, median
from time import perf_counter


def wilson_interval(hits, total):
    """Illustrative 95% interval for independent requests, not dependent sub-intents."""
    if not total:
        return None
    p = hits / total
    z = 1.96
    center = p + z ** 2 / (2 * total)
    radius = z * sqrt((p * (1 - p) + z ** 2 / (4 * total)) / total)
    return [round((center + sign * radius) / (1 + z ** 2 / total), 4) for sign in (-1, 1)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--skill-root", type=Path, default=Path(__file__).resolve().parents[2],
                        help="Checkout whose engine and guides should be evaluated")
    parser.add_argument("--cases", type=Path, default=Path(__file__).with_name("retrieval-cases.json"))
    parser.add_argument("--strict", action="store_true", help="fail if any labeled guide or resource expectation is missed")
    parser.add_argument("--min-guide-hits-at-3", type=int, help="require the given number of guide hits and every resource expectation")
    parser.add_argument("--diagnostic-depth", type=int, default=12, help="guide candidate range for diagnosing ranking and recall")
    parser.add_argument("--semantic-index", type=Path, help="prepared offline topic index directory")
    parser.add_argument("--lexical-only", action="store_true", help="disable concept and section-coverage ranking")
    parser.add_argument("--focus", action="store_true", help="score the actual compact suggestions at depth three")
    assistance = parser.add_mutually_exclusive_group()
    assistance.add_argument("--goals", type=Path, help="replay lists of key and source quote pairs with Focus")
    assistance.add_argument("--decisions", type=Path,
                        help="replay independently recorded query-to-decision lists with --focus")
    args = parser.parse_args()
    if args.semantic_index and args.lexical_only:
        parser.error("--semantic-index cannot be combined with --lexical-only")
    if args.goals and not args.focus:
        parser.error("--goals requires --focus")
    if args.decisions and not args.focus:
        parser.error("--decisions requires --focus")
    if args.focus and args.lexical_only:
        parser.error("--focus and --lexical-only are separate retrieval paths")
    root = args.skill_root.resolve()
    sys.path.insert(0, str(root / "engine"))
    from graph import compile_graph, find_resources
    import section_search

    start = perf_counter()
    graph = compile_graph(root)
    compile_ms = (perf_counter() - start) * 1000
    case_bytes = args.cases.read_bytes()
    cases = json.loads(case_bytes)
    if not isinstance(cases, list) or not cases:
        parser.error("case set must be a nonempty list")
    if args.diagnostic_depth < 5:
        parser.error("--diagnostic-depth must be at least 5")
    index_ms = None
    kwargs = {}
    if hasattr(section_search, "build_section_index"):
        start = perf_counter()
        options = {}
        if args.semantic_index:
            from semantic_search import SemanticIndex
            options["semantic"] = SemanticIndex(graph, args.semantic_index)
        kwargs = {"index": section_search.build_section_index(graph, root, **options), "lexical_only": args.lexical_only}
        index_ms = round((perf_counter() - start) * 1000, 1)
    elif args.lexical_only or args.semantic_index:
        parser.error("the selected checkout does not expose this ablation")
    if args.focus:
        import inspect
        if not hasattr(section_search, "focus_sections"):
            parser.error("the selected checkout does not provide Focus")
        focus_options = {}
        if "index" in inspect.signature(section_search.focus_sections).parameters:
            focus_options["index"] = kwargs["index"]
    predictions = None
    if args.decisions:
        if not hasattr(section_search, "decision_catalog"):
            parser.error("the selected checkout does not support decisions")
        decision_bytes = args.decisions.read_bytes()
        predictions = json.loads(decision_bytes)
        queries = [case["query"] for case in cases if "guides" in case]
        options = section_search.decision_catalog(graph)
        if (not isinstance(predictions, dict) or len(queries) != len(set(queries))
                or set(predictions) != set(queries)
                or any(not isinstance(items, list) or len(items) > 3
                       or any(not isinstance(item, str) or item not in options for item in items)
                       or len(items) != len(set(items)) for items in predictions.values())):
            parser.error("expected exactly one list of up to three distinct decisions per guide query")
    goals = None
    if args.goals:
        goal_bytes = args.goals.read_bytes()
        goals = json.loads(goal_bytes)
        queries = [case["query"] for case in cases if "guides" in case]
        if (not isinstance(goals, dict) or set(goals) != set(queries) or len(queries) != len(goals)
                or any(not isinstance(entries, list) or not entries for entries in goals.values())):
            parser.error("expected a list of goal pairs for each distinct guide query")
    rows = []
    for number, case in enumerate(cases, 1):
        task = {"permissions": case.get("permissions", []), "framework": case.get("framework", "react"), "mode": "Operate"}
        start = perf_counter()
        if "guides" in case:
            # Several sections of one guide count as a single destination.
            if args.focus:
                if predictions is not None:
                    focus_options["decisions"] = predictions[case["query"]]
                if goals is not None:
                    focus_options["goals"] = goals[case["query"]]
                result = section_search.focus_sections(graph, case["query"], task, **focus_options)
                ids = list(dict.fromkeys(hit["id"] for hit in result["suggestions"]))
            else:
                hits = section_search.search_sections(graph, case["query"], task, root=root,
                                                      limit=args.diagnostic_depth, **kwargs)
                ids = list(dict.fromkeys(hit["id"] for hit in hits if hit["compatible"]))
            groups = [case["guides"], *case.get("also_requires", [])]
            ranks = [min((ids.index(key) + 1 for key in group if key in ids), default=None) for group in groups]
            rank = max(ranks) if None not in ranks else None
            row = {**({"decisions": predictions[case["query"]]} if predictions is not None else {}),
                   "rank": rank, "top3": rank is not None and rank <= 3,
                   "intent_ranks": ranks, "expected_intents": groups,
                   "missing_intents": [i for i, v in enumerate(ranks, 1) if v is None],
                   "returned_top3": ids[:3], "returned_guides": ids}
            if goals is not None:
                row.update({key: result[key] for key in ("goals", "needs_review", "unassigned_text")})
        else:
            hits = find_resources(graph, case["query"], task)
            hit = next((hit for hit in hits if hit["id"] == case["resource"]), None)
            correct = hit is not None and hit["compatible"] == case["compatible"]
            if correct and "reasons" in case:
                correct = set(hit["blocked_reasons"]) == set(case["reasons"])
            row = {"resource_correct": correct, "returned_reasons": hit["blocked_reasons"] if hit else None}
        rows.append({"id": f"{args.cases.stem}-{number:03}", "kind": case.get("kind", "baseline"),
                     "query": case["query"], **row, "milliseconds": round((perf_counter() - start) * 1000, 1)})
    timings = {}
    for kind, field in (("guide", "rank"), ("resource", "resource_correct")):
        samples = sorted(r["milliseconds"] for r in rows if field in r)
        if samples:
            timings[kind] = {"n": len(samples), "median": round(median(samples), 2), "p95": samples[ceil(.95 * len(samples)) - 1]}
    intents = [rank for row in rows for rank in row.get("intent_ranks", [])]
    empty = sum(not group for row in rows for group in row.get("expected_intents", []))
    guide_ranks = [r["rank"] for r in rows if "rank" in r]
    if args.min_guide_hits_at_3 is not None and not 0 <= args.min_guide_hits_at_3 <= len(guide_ranks):
        parser.error("--min-guide-hits-at-3 must fit the guide case count")
    failures = [r["query"] for r in rows if not r.get("top3", r.get("resource_correct", False))]
    by_kind = {}
    for row in rows:
        counters = by_kind.setdefault(row["kind"], {"cases": 0, "pass": 0})
        counters["cases"] += 1
        counters["pass"] += row.get("top3", row.get("resource_correct", False))
    print(json.dumps({"revision": graph["revision"], "case_sha256": hashlib.sha256(case_bytes).hexdigest(),
                      "graph_compile_ms": round(compile_ms, 1), "index_build_ms": index_ms, "query_ms": timings,
                      **({"semantic_revision": options["semantic"].revision} if args.semantic_index else {}),
                      "mode": ("semantic-" if args.semantic_index else "") + ("goal-focus" if goals is not None else "assisted-focus" if predictions is not None else "focus" if args.focus
                               else "lexical" if args.lexical_only else "default"),
                      **({"goals_sha256": hashlib.sha256(goal_bytes).hexdigest()} if goals is not None else {}),
                      **({"decisions_sha256": hashlib.sha256(decision_bytes).hexdigest()} if predictions is not None else {}),
                      "guide_hit_rate_at_3_wilson95": wilson_interval(
                          sum(r is not None and r <= 3 for r in guide_ranks), len(guide_ranks)),
                      "candidate_depth": 3 if args.focus else args.diagnostic_depth, "by_kind": by_kind,
                      "intent_count": len(intents), "empty_intent_groups": empty,
                      "intent_hits_at_3": sum(rank is not None and rank <= 3 for rank in intents),
                      "guide_queries": len(guide_ranks),
                      **{f"guide_hits_at_{k}": sum(r is not None and r <= k for r in guide_ranks) for k in ((1, 3) if args.focus else (1, 3, 5))},
                      "all_intent_mrr": round(mean(1 / r if r else 0 for r in guide_ranks), 4) if guide_ranks else None,
                      "resource_queries": sum("resource_correct" in r for r in rows),
                      "resource_matches": sum(r.get("resource_correct", False) for r in rows),
                      "failures": failures, "cases": rows}, ensure_ascii=False, indent=2))
    if args.strict and failures:
        print(f"{len(failures)} retrieval expectations failed in {args.cases.name}", file=sys.stderr)
        return 1
    if args.min_guide_hits_at_3 is not None:
        hits = sum(r.get("top3", False) for r in rows)
        denied = sum(r.get("resource_correct") is False for r in rows)
        if hits < args.min_guide_hits_at_3 or denied:
            print(f"Retrieval gate failed: {hits}/{args.min_guide_hits_at_3} required guide hits, {denied} resource misses",
                  file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
