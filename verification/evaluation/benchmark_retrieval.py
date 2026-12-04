"""Measure offline guide ranking and resource eligibility on fixed bilingual tasks."""
import argparse
import json
import sys
from pathlib import Path
from time import perf_counter


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--skill-root", type=Path, default=Path(__file__).resolve().parents[2],
                        help="Checkout whose engine and guides should be evaluated")
    args = parser.parse_args()
    root = args.skill_root.resolve()
    sys.path.insert(0, str(root / "engine"))
    from graph import compile_graph, find_resources
    from section_search import search_sections

    graph = compile_graph(root)
    cases = json.loads(Path(__file__).with_name("retrieval-cases.json").read_text(encoding="utf-8"))
    rows = []
    for case in cases:
        task = {"permissions": case.get("permissions", []), "framework": case.get("framework", "react"), "mode": "Operate"}
        start = perf_counter()
        if "guides" in case:
            # Several sections of one guide count as a single destination.
            hits = search_sections(graph, case["query"], task, root=root)
            ids = list(dict.fromkeys(hit["id"] for hit in hits if hit["compatible"]))
            ranks = [ids.index(key) + 1 for key in case["guides"] if key in ids]
            rank = min(ranks, default=None)
            row = {"rank": rank, "top3": rank is not None and rank <= 3}
        else:
            hits = find_resources(graph, case["query"], task)
            hit = next((hit for hit in hits if hit["id"] == case["resource"]), None)
            row = {"resource_correct": hit is not None and hit["compatible"] == case["compatible"]}
        rows.append({"query": case["query"], **row, "milliseconds": round((perf_counter() - start) * 1000, 1)})
    print(json.dumps({"revision": graph["revision"], "guide_queries": sum("rank" in r for r in rows),
                      "guide_hits_at_3": sum(r.get("top3", False) for r in rows),
                      "resource_queries": sum("resource_correct" in r for r in rows),
                      "resource_matches": sum(r.get("resource_correct", False) for r in rows),
                      "cases": rows}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
