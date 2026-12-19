"""Traceable source passages for automatic Focus. No reads are acknowledged."""
from collections import defaultdict
from evidence import _prose, LINK
from relevance import separate_effects
from topic_search import features


def _passage_candidates(graph, lines, owner, terms, grounded, preferred, matched_line):
    """Keep headings out of the evidence. Score only direct prose, once per line."""
    result = []
    for section in graph["sections"][owner]:
        if section["level"] == 1:
            continue
        sid = section["id"]
        cues = grounded.get((owner, sid), {})
        weight = min(4, sum(cues.values()) * 2)
        weight += min(2, len(terms & features(section["title"])))
        if sid in preferred:
            weight += 6 / (1 + preferred.index(sid))
        for n, text in _prose(lines, section["start"], section["direct_end"]):
            local = terms & features(LINK.sub(r"\1", text))
            score = weight + min(4, len(local)) + (n == matched_line)
            if score:
                result.append((score, n, sid, lines[n-1] + "\n"))
    # Offer one useful line from each proposed chapter before repeating one.
    ranked = sorted(result, key=lambda row: (-row[0], row[1]))
    offered = set()
    primary, rest = [], []
    for row in ranked:
        sid = row[2]
        if sid in preferred and sid not in offered:
            primary.append(row)
            offered.add(sid)
        else:
            rest.append(row)
    return primary + rest


def automatic_brief(result, graph, lines, topics, budget=4096):
    """Give each owner a turn, then spend spare bytes on complete source lines."""
    positive, _ = separate_effects(result["query"])
    terms = features(positive)
    grounded = topics.grounded(positive)
    queues = {}
    for suggestion in result["suggestions"]:
        owner = suggestion["id"]
        chapters = [suggestion["section"], *suggestion.get("related_sections", [])]
        chapters.extend(item["section"] for item in result.get("coverage", []) if item["id"] == owner)
        queues[owner] = _passage_candidates(graph, lines[owner], owner, terms, grounded,
                                            list(dict.fromkeys(chapters)), suggestion.get("matched_line"))
    selected = defaultdict(list)
    remaining = budget
    supporting = []
    additional = set()
    if "goals" in result:
        # For explicit routes, reserve a first line per destination, then
        # share the rest. Supporting passages cannot displace routed prose.
        targets = defaultdict(dict)
        for goal in result["goals"]:
            if goal["status"] == "reader-selected":
                pins = targets[goal["id"], goal["section"]]
                if "requested_line" in goal:
                    pins[goal["requested_line"]] = None
        # One turn per chapter before a second pin. A requested line
        # also satisfies any unrestricted request for the same chapter.
        turns = sorted((i, order, owner, sid, pin)
                       for order, ((owner, sid), pins) in enumerate(targets.items())
                       for i, pin in enumerate(pins or [None]))
        for _, _, owner, sid, pin in turns:
            candidates = queues[owner]
            for row in candidates:
                _, n, chapter, text = row
                if sid == chapter and pin in (None, n) and len(text.encode()) <= remaining:
                    selected[owner].append((n, sid, text))
                    remaining -= len(text.encode())
                    candidates.remove(row)
                    break
        for owner, candidates in queues.items():
            requested = []
            for row in candidates:
                score, n, sid, text = row
                if (owner, sid) in targets:
                    requested.append(row)
                elif score >= 2 and grounded.get((owner, sid)) and not result["excluded_effects"]:
                    # Positive chapter vocabulary plus heading, prose or a
                    # sufficiently specific anchor. Never add another guide.
                    supporting.append((owner, score, n, sid, text))
            queues[owner] = requested
    share = remaining // max(1, len(queues))
    # Reserve a fair share for each owner. Revisit skipped long lines only
    # after every owner has had an opportunity to supply evidence.
    deferred = []
    for owner, candidates in queues.items():
        available = share
        for score, n, sid, text in candidates:
            size = len(text.encode())
            if size <= available:
                selected[owner].append((n, sid, text))
                available -= size
                remaining -= size
            else:
                deferred.append((owner, score, n, sid, text))
    for owner, _, n, sid, text in sorted(deferred, key=lambda row: -row[1]):
        size = len(text.encode())
        if size <= remaining:
            selected[owner].append((n, sid, text))
            remaining -= size
    # Return at most one supplementary line per guide with spare room.
    supplemented = set()
    for owner, _, n, sid, text in sorted(supporting, key=lambda row: -row[1]):
        size = len(text.encode())
        if not selected[owner] or owner in supplemented or size > remaining:
            continue
        selected[owner].append((n, sid, text))
        additional.add((owner, sid))
        supplemented.add(owner)
        remaining -= size
    reading = []
    for owner in queues:
        path = graph["nodes"][owner]["path"]
        previous, end = None, 0
        for n, sid, text in sorted(selected[owner]):
            if previous == sid and n == end + 1:
                reading[-1]["text"] += text
                end = n
                continue
            previous, end = sid, n
            reading.append({"id": owner, "section": sid, "source": f"{path}#L{n}",
                            "text": text, "continue_with": ["excerpt", owner, sid]})
            if (owner, sid) in additional:
                reading[-1]["supporting"] = True
    reading.sort(key=lambda item: bool(item.get("supporting")))
    return {**result, "reading": reading, "text_bytes": budget - remaining,
            "without_excerpt": [owner for owner in queues if not selected[owner]]}
