"""Bind a reader's choices to source spans. Never infer that work is complete."""
import re

from graph import incompatibilities
from relevance import separate_effects


def plan_outcomes(graph, query, goals, task, excluded):
    """Retain every goal, even when several share a guide or exceed the batch."""
    entries = graph["retrieval_concepts"]
    active, refusals = separate_effects(query)
    chosen = {}
    rows = []
    spans = []
    for number, goal in enumerate(goals, 1):
        if (not isinstance(goal, (list, tuple)) or len(goal) != 2
                or not all(isinstance(t, str) and t.strip() for t in goal)):
            raise ValueError("Each goal needs a decision key and a nonempty source quote")
        key, quote = goal
        if key != "?" and "purpose" not in entries.get(key, {}):
            raise ValueError("Unknown goal decision: " + key)
        start = query.find(quote)
        if start < 0:
            raise ValueError(f"Goal {number} must quote the original request exactly")
        end = start + len(quote)
        spans.append((start, end))
        row = {"number": number, "key": key, "quote": quote, "span": [start, end]}
        rows.append(row)
        if query.find(quote, start + 1) >= 0:
            row["ambiguous_span"] = True
        if key in excluded or (refusals and quote not in active):
            row["status"] = "check-exclusion"
            continue
        if key == "?":
            row["status"] = "unassigned"
            continue
        owner = entries[key]["guides"][0]
        row["id"] = owner
        blocked = incompatibilities(graph["nodes"][owner], task)
        if blocked:
            row.update(status="incompatible", reasons=blocked)
        elif owner not in chosen and len(chosen) >= 3:
            row["status"] = "deferred"
        else:
            chosen.setdefault(owner, key)
            row["status"] = "pending"

    # Report untouched source text, including context. Mask overlapping ranges
    # only once. Repeated phrases require longer quotes to identify an occurrence.
    unused = []
    cursor = 0
    for start, end in sorted(spans) + [(len(query), len(query))]:
        fragment = query[cursor:start]
        if re.search(r"\w", fragment):
            unused.append({"span": [cursor, start], "text": fragment})
        cursor = max(cursor, end)
    return list(chosen.values()), rows, unused


def locate_outcomes(rows, suggestions, ranked):
    """Check for local chapter evidence independently of forced reading priority."""
    selected = {hit["id"] for hit in suggestions}
    review = []
    for row in rows:
        if row["status"] == "pending":
            matches = ranked[row["quote"]]
            hit = next((item for item in matches if item["id"] == row["id"] and item["compatible"]), None)
            if row["id"] not in selected:
                row["status"] = "not-selected"
            elif hit is None or hit["score"] < 6:
                row["status"] = "no-local-evidence"
            else:
                row.update({k: hit[k] for k in ("section", "path", "matched_line", "title")})
                row["status"] = ("located" if hit["score"] >= max(10, .5 * matches[0]["score"])
                                 else "weak-evidence")
        if row["status"] != "located" or row.get("ambiguous_span"):
            review.append(row["number"])
    return review


def chapter_options(graph, rows, review):
    """Expose real destinations for unresolved quotes without another search.

    List each selected guide once. A chapter is an option for inspection,
    never a positive coverage signal. Use the shallowest available outline.
    """
    options = {}
    for row in rows:
        if row["number"] not in review or row["status"] not in {
                "no-local-evidence", "weak-evidence", "located"}:
            continue
        owner = row["id"]
        if owner in options:
            continue
        sections = graph["sections"][owner]
        level = min((item["level"] for item in sections if item["level"] > 1), default=1)
        options[owner] = {item["id"]: item["title"] for item in sections if item["level"] == level}
    return options
