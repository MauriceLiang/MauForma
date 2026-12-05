"""Measure offline guide ranking and resource eligibility on fixed bilingual tasks."""
import argparse
import json
import sys
from math import ceil
from pathlib import Path
from statistics import mean, median
from time import perf_counter


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--skill-root", type=Path, default=Path(__file__).resolve().parents[2],
                        help="Checkout whose engine and guides should be evaluated")
    parser.add_argument("--cases", type=Path, default=Path(__file__).with_name("retrieval-cases.json"))
    parser.add_argument("--strict", action="store_true", help="fail if any labeled guide or resource expectation is missed")
    args = parser.parse_args()
    root = args.skill_root.resolve()
    sys.path.insert(0, str(root / "engine"))
    from graph import compile_graph, find_resources
    from section_search import search_sections

    start = perf_counter()
    graph = compile_graph(root)
    compile_ms = (perf_counter() - start) * 1000
    cases = json.loads(args.cases.read_text(encoding="utf-8"))
    if not isinstance(cases, list) or not cases:
        parser.error("case set must be a nonempty list")
    rows = []
    for case in cases:
        task = {"permissions": case.get("permissions", []), "framework": case.get("framework", "react"), "mode": "Operate"}
        start = perf_counter()
        if "guides" in case:
            # Several sections of one guide count as a single destination.
            hits = search_sections(graph, case["query"], task, root=root)
            ids = list(dict.fromkeys(hit["id"] for hit in hits if hit["compatible"]))
            groups = [case["guides"], *case.get("also_requires", [])]
            ranks = [min((ids.index(key) + 1 for key in group if key in ids), default=None) for group in groups]
            rank = max(ranks) if None not in ranks else None
            row = {"rank": rank, "top3": rank is not None and rank <= 3,
                   "intent_ranks": ranks, "returned_top3": ids[:3], "returned_guides": ids}
        else:
            hits = find_resources(graph, case["query"], task)
            hit = next((hit for hit in hits if hit["id"] == case["resource"]), None)
            correct = hit is not None and hit["compatible"] == case["compatible"]
            if correct and "reasons" in case:
                correct = set(hit["blocked_reasons"]) == set(case["reasons"])
            row = {"resource_correct": correct, "returned_reasons": hit["blocked_reasons"] if hit else None}
        rows.append({"kind": case.get("kind", "baseline"), "query": case["query"], **row, "milliseconds": round((perf_counter() - start) * 1000, 1)})
    timings = {}
    for kind, field in (("guide", "rank"), ("resource", "resource_correct")):
        samples = sorted(r["milliseconds"] for r in rows if field in r)
        if samples:
            timings[kind] = {"n": len(samples), "median": round(median(samples), 2), "p95": samples[ceil(.95 * len(samples)) - 1]}
    guide_ranks = [r["rank"] for r in rows if "rank" in r]
    failures = [r["query"] for r in rows if not r.get("top3", r.get("resource_correct", False))]
    print(json.dumps({"revision": graph["revision"], "graph_compile_ms": round(compile_ms, 1), "query_ms": timings,
                      "guide_queries": len(guide_ranks),
                      **{f"guide_hits_at_{k}": sum(r is not None and r <= k for r in guide_ranks) for k in (1, 3, 5)},
                      "all_intent_mrr": round(mean(1 / r if r else 0 for r in guide_ranks), 4) if guide_ranks else None,
                      "resource_queries": sum("resource_correct" in r for r in rows),
                      "resource_matches": sum(r.get("resource_correct", False) for r in rows),
                      "failures": failures, "cases": rows}, ensure_ascii=False, indent=2))
    if args.strict and failures:
        print(f"{len(failures)} retrieval expectations failed in {args.cases.name}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
