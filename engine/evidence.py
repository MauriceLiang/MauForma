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


def _prose(lines, start=0, end=None):
    """Keep line numbers while ignoring headings and fenced examples."""
    fence = ""
    for n in range(start, len(lines) if end is None else end):
        line = lines[n].strip()
        if fence:
            if line.startswith(fence) and not line[len(fence):].strip(fence[0]):
                fence = ""
            continue
        marker = re.match(r"^```+|^~~~+", line)
        if marker:
            fence = marker.group()
        elif line and not line.startswith(("#", "<!--")):
            yield n + 1, line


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
            for n, line in _prose(lines[owner], section["start"], section["direct_end"]):
                for part in _windows(line):
                    words = features(LINK.sub(r"\1", part)) & terms
                    if words:
                        found.update(words)
                        rows.append((owner, section["id"], n, part, words))
            freq.update(found)
    return rows, {w: log1p(count / df) for w, df in freq.items()}


def _distinct(words):
    # One contiguous Han phrase should not vote again for each substring.
    return sorted(w for w in words if w.isascii() or not any(w != v and w in v for v in words))


def _best_passages(rows, weights, wanted):
    best = {}
    for owner, sid, line, part, words in rows:
        distinct = _distinct(words & wanted)
        if not distinct:
            continue
        score = sum(weights[w] for w in distinct)
        address = (owner, sid)
        if address not in best or score > best[address][0]:
            best[address] = (score, distinct, line, part)
    return best


def project_checks(brief):
    """Route unresolved goals to project evidence without changing retrieval."""
    pending = []
    for goal in brief["goals"]:
        if goal.get("ambiguous_span"):
            continue
        if goal.get("partial") or goal["status"] in ("unassigned", "weak-evidence", "no-local-evidence"):
            pending.append(goal["number"])
    if pending:
        brief["project_checks"] = {
            "goals": pending,
            "source": "core/WORKFLOW.md#resolve-a-knowledge-gap",
            "check": "Trace the missing rule to its owner. Verify the requested change and one preserved state.",
        }


def mark_partial(brief, numbers):
    """Preserve useful source addresses and record the reader's remaining uncertainty."""
    review = set(brief["needs_review"])
    for number in numbers:
        if not 1 <= number <= len(brief["goals"]):
            raise ValueError("Use an existing goal number for --partial")
        goal = brief["goals"][number - 1]
        if goal["status"] not in ("reader-selected", "located"):
            raise ValueError("Partial support requires a readable chapter")
        goal["partial"] = True
        review.add(number)
    brief["needs_review"] = sorted(review)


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
        # Instructions often span several sentences. Credit only visible text,
        # and compare a challenger with the whole passage already available.
        body = "\n".join(line for _, line in _prose(shown.splitlines()))
        visible = features(LINK.sub(r"\1", body)) & wanted
        local = _distinct(visible)
        strength = sum(weights.get(w, 0) for w in local)
        options = []
        for owner, sid in sorted(best, key=lambda k: (-best[k][0], k)):
            score, matched, line, part = best[owner, sid]
            if scoped and owner != current[0]:
                continue
            new = set(matched) - visible
            if len(matched) < 2 or not new or score <= strength or part in shown:
                continue
            # A different guide must contribute independent evidence. Two
            # incidental words elsewhere should not displace a useful source.
            if owner != current[0] and local and len(new) < 2:
                continue
            options.append({"key": handles[owner] + "#" + sid,
                            "source": f"{graph['nodes'][owner]['path']}#L{line}",
                            "text": part})
            if len(options) == 2:
                break
        # A better lexical match is an invitation to compare, never a veto.
        if not local or (len(local) == 1 and options):
            review.add(number)
        goal["comparison"] = {"alternatives": options, "local_terms": len(local)}
    brief["needs_review"] = sorted(review)
    return brief
