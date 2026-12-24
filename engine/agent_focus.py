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
        if expand:
            ranked = sorted(words, key=lambda k: (k in known, not frequency[k], frequency[k]))
            hints = ", ".join(sorted(words[k] for k in ranked[:10]))
            inventory.append(f"@{n} {length}B [{hints}]")
        else:
            # Keep only distinctive cross-topic cues on the cacheable map.
            inventory.extend(words[k] for k in words if k not in known and frequency[k] == 1)
    if expand:
        suffix = "".join("\n  " + row for row in inventory)
    else:
        hints = ", ".join(sorted(dict.fromkeys(inventory))[:2])
        suffix = f" [{hints}]" if hints else ""
    return f"{size}B {label}{suffix}"


def _prose_size(lines, section):
    return sum(len(lines[n-1].encode()) + 1
               for n, _ in _prose(lines, section["start"], section["direct_end"]))


def focus_map(graph, keys=(), lines=None, *, compact=False):
    codes = _addresses(graph)
    addresses = {address: code for code, address in codes.items()}
    handles = []
    for code in keys:
        if code not in codes:
            raise ValueError("Unknown Focus code: " + code)
        handles.append(codes[code].partition("#")[0])
    if compact and not keys:
        for code, name in sorted(codes.items(), key=lambda item: item[1]):
            if "#" in name:
                continue
            owner = graph["retrieval_concepts"][name]["guides"][0]
            title = graph["sections"][owner][0]["title"]
            yield code, owner, False, title
        return
    frequency = Counter(t for pairs in graph["guide_topics"].values()
                        for label, *_ in pairs for t in _terms(label))
    frequency.update(t for sections in graph.get("chapter_vocabulary", {}).values()
                     for cues in sections.values() for t in _terms(cues))
    for address, label in chapter_catalog(graph, handles):
        key, _, sid = address.partition("#")
        owner = graph["retrieval_concepts"][key]["guides"][0]
        if sid and lines is not None:
            section = next(s for s in graph["sections"][owner] if s["id"] == sid)
            if compact:
                size = _prose_size(lines[owner], section)
                label = f"{size}B {label}"
            else:
                label = _chapter_summary(lines[owner], section, label, bool(keys), frequency)
        # An unexpanded guide is a directory, not a passage.
        yield addresses[address], owner, bool(sid), label


def route_focus(graph, query, task, routes, lines, *, compound=False):
    """Keep the user's text and explicitly account for each requested chapter."""
    codes = _addresses(graph)
    requests = []
    for number, (code_list, quote) in enumerate(routes, 1):
        for priority, token in enumerate(dict.fromkeys(code_list.split(","))):
            code, sep, line = token.partition("@")
            if sep and (code == "?" or not re.fullmatch(r"[1-9][0-9]{0,8}", line)):
                raise ValueError("Expected a chapter code followed by @ and a source line")
            if code == "?":
                address = "?"
            elif "#" not in codes.get(code, ""):
                raise ValueError(f"Expected a chapter code. Check decisions --focus-map for {code!r}")
            else:
                address = codes[code]
            requests.append((priority, number, (address, quote), int(line) if sep else None))
    # Cover a distinct outcome before admitting another chapter for the
    # same span. Keep the legacy traversal for callers requesting one batch.
    if compound:
        requests.sort(key=lambda item: item[0])
    active, guards = separate_effects(query)
    excluded = set()
    if guards:
        index = build_section_index(graph, guide_lines=lines)
        excluded = excluded_decisions(graph, query, index)
    choices = [item[2] for item in requests]
    limit = 3
    if compound:
        limit = max(limit, len({quote for address, quote in choices
                                if address != "?" and quote in active}))
    _, goals, unused = plan_outcomes(graph, query, choices, task, excluded, guide_limit=limit)
    chapters = defaultdict(dict)
    for goal, (_, number, _, pin) in zip(goals, requests):
        if compound:
            goal["outcome"] = number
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
    result = {"query": query, "goals": goals, "suggestions": suggestions, "selection_required": True,
              "unassigned_text": [row["text"] for row in unused], "excluded_effects": guards}
    if compound:
        owners = list(chapters)
        result["batches"] = [owners[i:i+3] for i in range(0, len(owners), 3)]
    return result


def review_routes(brief):
    """Distinguish a requested destination from evidence actually returned."""
    visible = defaultdict(dict)
    for index, row in enumerate(brief["reading"]):
        if not row.get("supporting"):
            start = int(row["source"].rsplit("#L", 1)[1])
            lines = range(start, start + row["text"].count("\n"))
            visible[row["id"], row["section"]].update(dict.fromkeys(lines, index))
    review = []
    evidence = {}
    for goal in brief["goals"]:
        selected = goal["status"] == "reader-selected"
        shown = visible.get((goal["id"], goal["section"])) if selected else None
        goal["served"] = bool(shown) and ("requested_line" not in goal or goal["requested_line"] in shown)
        if "outcome" in goal:
            item = evidence.setdefault(goal["outcome"], {
                "outcome": goal["outcome"], "quote": goal["quote"],
                "reading_indices": [], "unavailable": []})
            if goal["served"]:
                indices = ([shown[goal["requested_line"]]] if "requested_line" in goal
                           else dict.fromkeys(shown.values()))
                for i in indices:
                    if i not in item["reading_indices"]:
                        item["reading_indices"].append(i)
            else:
                item["unavailable"].append(goal["number"])
        if not goal["served"] or goal.get("ambiguous_span"):
            review.append(goal["number"])
    brief["needs_review"] = review
    if "batches" in brief:
        brief["evidence_by_outcome"] = list(evidence.values())
        brief["review_outcomes"] = sorted({g["outcome"] for g in brief["goals"]
                                           if not g["served"] or g.get("ambiguous_span")})


def shortlist(graph, query, lines, *, byte_limit=1536):
    """List a few directly routable chapters without loading a directory into chat."""
    from section_search import focus_sections
    from automatic import passage_candidates
    from topic_search import features

    if not query.strip():
        raise ValueError("Expected a non-empty request")
    index = build_section_index(graph, guide_lines=lines)
    denied = excluded_decisions(graph, query, index)
    codes = {address: code for code, address in _addresses(graph).items()}
    handles = {item["guides"][0]: key for key, item in graph["retrieval_concepts"].items()
               if item.get("manual")}
    # Use the same eligible owners and direct prose as Focus. Surface the best
    # chapter from each owner before offering a second from the same guide.
    positive, _ = separate_effects(query)
    terms = features(positive)
    grounded = index.topics.grounded(positive)
    topics = index.topics.search(positive)
    choices = focus_sections(graph, query, {}, index=index)
    queues = []
    for hit in choices["suggestions"]:
        owner = hit["id"]
        key = handles.get(owner)
        if not key or key in denied:
            continue
        # A guide introduction can win on general language. Keep a direct
        # bilingual chapter match ahead of incidental body overlap.
        chapters = [address.partition("#")[2] for address in
                    sorted(topics, key=lambda k: -topics[k][0])
                    if address.startswith(owner + "#")]
        preferred = list(dict.fromkeys([hit["section"], *chapters,
                                         *hit.get("related_sections", [])]))
        passages = passage_candidates(graph, lines[owner], owner, terms, grounded,
                                      preferred, hit.get("matched_line"))
        sections = {s["id"]: s for s in graph["sections"][owner]}
        queue = []
        for sid in dict.fromkeys(row[2] for row in passages):
            code = codes.get(key + "#" + sid)
            if not code:
                continue
            chapter = sections[sid]
            size = _prose_size(lines[owner], chapter)
            queue.append(f"{code} {size}B [{owner.removeprefix('guide.')}] {chapter['title']}")
            if len(queue) == 6:
                break
        queues.append(queue)
    count = 0
    for i in range(6):
        for queue in queues:
            if i >= len(queue):
                continue
            row = queue[i]
            cost = len(row.encode()) + 1
            if cost <= byte_limit:
                yield row
                byte_limit -= cost
                count += 1
                if count == 6:
                    return
