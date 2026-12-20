"""Bind a reader's choices to source spans. Never infer that work is complete."""
import re

from graph import incompatibilities
from chapters import resolve_chapter
from relevance import separate_effects


def plan_outcomes(graph, query, goals, task, excluded, *, guide_limit=3):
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
        address, quote = goal
        key, separator, chapter = address.partition("#")
        if separator and (not chapter or not entries.get(key, {}).get("manual")):
            raise ValueError("Expected a guide key and stable chapter ID")
        if key != "?" and "purpose" not in entries.get(key, {}):
            raise ValueError("Unknown goal decision: " + key)
        start = query.find(quote)
        if start < 0:
            raise ValueError(f"Goal {number} must quote the original request exactly")
        end = start + len(quote)
        spans.append((start, end))
        row = {"number": number, "key": address, "quote": quote, "span": [start, end]}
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
        elif owner not in chosen and len(chosen) >= guide_limit:
            row["status"] = "deferred"
        else:
            chosen.setdefault(owner, key)
            if chapter:
                section = resolve_chapter(graph, owner, chapter)
                row.update(status="reader-selected", section=section["id"], title=section["title"],
                           path=graph["nodes"][owner]["path"], start=section["start"], end=section["end"])
            else:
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
        if row["status"] == "reader-selected" and row["id"] not in selected:
            row["status"] = "not-selected"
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
        if row["status"] not in ("located", "reader-selected") or row.get("ambiguous_span"):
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


def direct_choices(graph, query, goals, task):
    """Skip retrieval only for exact destinations without contextual exclusions."""
    if not goals or any("#" not in key and key != "?" for key, _ in goals):
        return None
    if separate_effects(query)[1]:
        return None
    _, rows, unused = plan_outcomes(graph, query, goals, task, set())
    review = [row["number"] for row in rows
              if row["status"] != "reader-selected" or row.get("ambiguous_span")]
    return {"goals": rows, "needs_review": review, "unassigned_text": unused,
            "excluded_effects": [], "chapter_options": {}}
