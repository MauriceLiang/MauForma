"""Contrast a reader's interpretation against source prose, without changing goals."""
from collections import Counter
from math import log1p
import re

from graph import incompatibilities
from relevance import separate_effects
from topic_search import features

# A short contrast must be traceable to one line. Avoid matching link targets.
LINK = re.compile(r"\[([^\]\n]+)\]\([^\s)]+\)")
BREAK = re.compile(r"(?<=[.!?。！？])\s+|(?<=[。！？])")


def _windows(line):
    """Keep the match in view even near the end of a long UTF-8 line."""
    for sentence in BREAK.split(line):
        tail = sentence.encode()
        while len(tail) > 256:
            yield tail[:256].decode(errors="ignore")
            tail = tail[160:]
        yield tail.decode(errors="ignore")


def _passages(graph, lines, task, owners, terms):
    """Index just the requested vocabulary, once for the whole batch."""
    freq = Counter()
    rows = []
    count = 0
    for owner, sections in graph["sections"].items():
        if owner not in owners or incompatibilities(graph["nodes"][owner], task):
            continue
        for section in sections:
            if section["level"] == 1:
                continue
            count += 1
            found = set()
            for n in range(section["start"] + 1, section["direct_end"] + 1):
                line = lines[owner][n - 1].strip()
                if not line or line.startswith(("#", "```", "~~~", "<!--")):
                    continue
                for part in _windows(line):
                    words = features(LINK.sub(r"\1", part)) & terms
                    if words:
                        found.update(words)
                        rows.append((owner, section["id"], n, part, words))
            freq.update(found)
    return rows, {w: log1p(count / df) for w, df in freq.items()}


def _best_passages(rows, weights, wanted):
    best = {}
    for owner, sid, line, part, words in rows:
        common = words & wanted
        # One contiguous Han phrase shouldn't vote again for each substring.
        distinct = sorted(w for w in common if w.isascii() or not any(w != v and w in v for v in common))
        if not distinct:
            continue
        score = sum(weights[w] for w in distinct)
        address = (owner, sid)
        if address not in best or score > best[address][0]:
            best[address] = (score, len(distinct), line, part)
    return best


def contrast(brief, graph, lines, task, cues):
    """Attach advisory candidates. No candidate consumes or replaces a Focus slot."""
    goals = {g["number"]: g for g in brief["goals"]}
    searches = {}
    seen = set()
    if len(cues) > 3:
        raise ValueError("Compare at most three goals per reading batch")
    for raw, text in cues:
        number = int(raw)
        if number not in goals or number in seen or len(text) > 240 or not features(text):
            raise ValueError("Use one short, meaningful cue per existing goal number")
        seen.add(number)
        goal = goals[number]
        if goal["status"] in ("incompatible", "check-exclusion", "deferred") or goal.get("ambiguous_span"):
            continue
        if separate_effects(text)[1]:
            raise ValueError("Describe only the desired behavior in a cue")
        searches[number] = features(text)
    if not searches:
        return brief
    handles = {item["guides"][0]: key for key, item in graph["retrieval_concepts"].items()
               if item.get("manual")}
    # With exclusions, stay inside the already permitted guide for each goal.
    scoped = bool(brief["excluded_effects"])
    owners = {goals[n].get("id") for n in searches} if scoped else handles.keys()
    rows, weights = _passages(graph, lines, task, owners, set().union(*searches.values()))
    review = set(brief["needs_review"])
    for number, wanted in searches.items():
        goal = goals[number]
        current = (goal.get("id"), goal.get("section"))
        best = _best_passages(rows, weights, wanted)
        shown = next((r["text"] for r in brief["reading"] if number in r["goals"]), "")
        local = best.get(current)
        strength = local[0] if local and local[3] in shown else 0
        options = []
        for owner, sid in sorted(best, key=lambda k: (-best[k][0], k)):
            score, count, line, part = best[owner, sid]
            if scoped and owner != current[0]:
                continue
            if count < 2 or score <= strength or part in shown:
                continue
            options.append({"key": handles[owner] + "#" + sid,
                            "source": f"{graph['nodes'][owner]['path']}#L{line}",
                            "text": part})
            if len(options) == 2:
                break
        if options or not strength:
            review.add(number)
        goal["comparison"] = {"alternatives": options, "local_terms": local[1] if strength else 0}
    brief["needs_review"] = sorted(review)
    return brief
