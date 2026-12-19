"""Use the active reader's semantic choices without a second inference service."""
from collections import Counter, defaultdict
import re
from hashlib import sha256

from chapters import chapter_catalog
from evidence import _prose, LINK
from outcomes import plan_outcomes
from relevance import separate_effects, stem
from topic_search import STOP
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


def _terms(text):
    """Use display words only, keeping an intact term for each stem."""
    return {stem(t): t for t in re.findall(r"[a-z]{4,}", LINK.sub(r"\1", text).casefold())
            if t not in STOP and t not in {"keep", "check", "show", "test", "give", "provide", "preserve"}}


def _chapter_summary(lines, section, label, expand, frequency):
    """Prefer distinguishing terms missing from the topic. Never print source prose."""
    size = 0
    inventory = []
    known = set(_terms(label))
    for n, text in _prose(lines, section["start"], section["direct_end"]):
        length = len(lines[n-1].encode()) + 1
        size += length
        words = _terms(text)
        # Terms from other topics reveal secondary responsibilities. Break
        # ties by source order, with generic words behind distinctive ones.
        ranked = sorted(words, key=lambda k: (k in known, not frequency[k], frequency[k]))
        if expand:
            hints = ", ".join(sorted(words[k] for k in ranked[:10]))
            inventory.append(f"@{n} {length}B [{hints}]")
        else:
            inventory.extend(words[k] for k in ranked if k not in known and frequency[k])
    if expand:
        suffix = "".join("\n  " + row for row in inventory)
    else:
        hints = ", ".join(sorted(dict.fromkeys(inventory), key=lambda t: frequency[stem(t)])[:4])
        suffix = f" [{hints}]" if hints else ""
    return f"{size}B {label}{suffix}"


def focus_map(graph, keys=(), lines=None):
    codes = _addresses(graph)
    addresses = {address: code for code, address in codes.items()}
    handles = []
    for code in keys:
        if code not in codes:
            raise ValueError("Unknown Focus code: " + code)
        handles.append(codes[code].partition("#")[0])
    frequency = Counter(t for pairs in graph["guide_topics"].values()
                        for label, *_ in pairs for t in _terms(label))
    frequency.update(t for sections in graph.get("chapter_vocabulary", {}).values()
                     for cues in sections.values() for t in _terms(cues))
    for address, label in chapter_catalog(graph, handles):
        key, _, sid = address.partition("#")
        owner = graph["retrieval_concepts"][key]["guides"][0]
        if sid and lines is not None:
            section = next(s for s in graph["sections"][owner] if s["id"] == sid)
            label = _chapter_summary(lines[owner], section, label, bool(keys), frequency)
        # An unexpanded guide is a directory, not a passage.
        yield addresses[address], owner, bool(sid), label


def route_focus(graph, query, task, routes, lines):
    """Keep the user's text and explicitly account for each requested chapter."""
    codes = _addresses(graph)
    choices = []
    pins = []
    for code_list, quote in routes:
        for token in dict.fromkeys(code_list.split(",")):
            code, sep, line = token.partition("@")
            if sep and (code == "?" or not re.fullmatch(r"[1-9][0-9]{0,8}", line)):
                raise ValueError("Expected a chapter code followed by @ and a source line")
            pins.append(int(line) if sep else None)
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
    for goal, pin in zip(goals, pins):
        if goal["status"] == "reader-selected":
            if pin is not None:
                owner = goal["id"]
                section = next(s for s in graph["sections"][owner] if s["id"] == goal["section"])
                if not any(n == pin for n, _ in _prose(lines[owner], section["start"], section["direct_end"])):
                    raise ValueError("Requested line is not direct prose in the chosen chapter")
                goal["requested_line"] = pin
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
    visible = defaultdict(set)
    for row in brief["reading"]:
        if not row.get("supporting"):
            start = int(row["source"].rsplit("#L", 1)[1])
            visible[row["id"], row["section"]].update(range(start, start + row["text"].count("\n")))
    review = []
    for goal in brief["goals"]:
        selected = goal["status"] == "reader-selected"
        shown = visible.get((goal["id"], goal["section"])) if selected else None
        goal["served"] = bool(shown) and ("requested_line" not in goal or goal["requested_line"] in shown)
        if not goal["served"] or goal.get("ambiguous_span"):
            review.append(goal["number"])
    brief["needs_review"] = review
