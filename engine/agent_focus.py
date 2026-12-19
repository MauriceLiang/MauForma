"""Use the active reader's semantic choices without a second inference service."""
from collections import Counter, defaultdict
import re
from hashlib import sha256

from chapters import chapter_catalog
from evidence import _prose, LINK
from topic_search import STOP
from outcomes import plan_outcomes
from relevance import separate_effects
from section_search import build_section_index, excluded_decisions


def _addresses(graph):
    # The same address always has the same code. Never bind a code by row order.
    handles = {entry["guides"][0]: key for key, entry in graph["retrieval_concepts"].items()
               if entry.get("manual")}
    codes = {}
    for owner, handle in handles.items():
        for sid in ["", *(s["id"] for s in graph["sections"][owner] if s["level"] > 1)]:
            address = handle + ("#" + sid if sid else "")
            code = sha256(address.encode()).hexdigest()[:6]
            if code in codes:
                raise ValueError("Ambiguous Focus code for " + address)
            codes[code] = address
    return codes


def _chapter_summary(lines, section, expand):
    """Measure the exact material eligible for a brief. Do not expose prose."""
    size = 0
    counts = Counter()
    for n, text in _prose(lines, section["start"], section["direct_end"]):
        size += len(lines[n-1].encode()) + 1
        if expand:
            words = re.findall(r"[a-z]{4,}", LINK.sub(r"\1", text).casefold())
            counts.update(t for t in words if t not in STOP and t not in
                          {"keep", "check", "show", "test", "give", "provide", "preserve"})
    # Expanded entries use a short term inventory rather than a body preview.
    hints = ", ".join(sorted(t for t, _ in counts.most_common(8)))
    return f"{size}B " + (f"[{hints}] " if hints else "")


def focus_map(graph, keys=(), lines=None):
    codes = _addresses(graph)
    addresses = {address: code for code, address in codes.items()}
    handles = []
    for code in keys:
        if code not in codes:
            raise ValueError("Unknown Focus code: " + code)
        handles.append(codes[code].partition("#")[0])
    for address, label in chapter_catalog(graph, handles):
        key, _, sid = address.partition("#")
        owner = graph["retrieval_concepts"][key]["guides"][0]
        if sid and lines is not None:
            section = next(s for s in graph["sections"][owner] if s["id"] == sid)
            label = _chapter_summary(lines[owner], section, bool(keys)) + label
        # An unexpanded guide is a directory, not a passage.
        yield addresses[address], owner, bool(sid), label


def route_focus(graph, query, task, routes, lines):
    """Keep the user's text and explicitly account for each requested chapter."""
    codes = _addresses(graph)
    choices = []
    for code_list, quote in routes:
        for code in dict.fromkeys(code_list.split(",")):
            if code == "?":
                choices.append(("?", quote))
            elif "#" not in codes.get(code, ""):
                raise ValueError(f"Expected a chapter code. Check decisions --focus-map for {code!r}")
            else:
                choices.append((codes[code], quote))
    _, guards = separate_effects(query)
    excluded = set()
    if guards:
        index = build_section_index(graph, guide_lines=lines)
        excluded = excluded_decisions(graph, query, index)
    _, goals, unused = plan_outcomes(graph, query, choices, task, excluded)
    chapters = defaultdict(dict)
    for goal in goals:
        if goal["status"] == "reader-selected":
            chapters[goal["id"]][goal["section"]] = None
    suggestions = []
    for owner, ids in chapters.items():
        first, *extra = ids
        suggestions.append({"id": owner, "section": first, "related_sections": extra,
                            "path": graph["nodes"][owner]["path"]})
    return {"query": query, "goals": goals, "suggestions": suggestions, "selection_required": True,
            "unassigned_text": [row["text"] for row in unused], "excluded_effects": guards}


def review_routes(brief):
    """Distinguish a requested destination from evidence actually returned."""
    visible = {(row["id"], row["section"]) for row in brief["reading"]}
    review = []
    for goal in brief["goals"]:
        selected = goal["status"] == "reader-selected"
        goal["served"] = selected and (goal["id"], goal["section"]) in visible
        if not goal["served"] or goal.get("ambiguous_span"):
            review.append(goal["number"])
    brief["needs_review"] = review
