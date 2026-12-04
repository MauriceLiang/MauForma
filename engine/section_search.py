"""Rank direct guide sections using their text and the graph's bilingual vocabulary."""
import math
import re
from collections import Counter, defaultdict

from graph import ROOT, incompatibilities, match, normalized

STOP = set("a an the of to on and or i in at for how do does this that is are as with while it".split())
WORDS = re.compile(r"[a-z0-9]+|[\u3400-\u9fff]+")


def tokens(text):
    result = set()
    for word in WORDS.findall(normalized(text)):
        if word.isascii():
            if len(word) > 1 and word not in STOP:
                result.add(word)
        else:
            result.update(word[i:i + 2] for i in range(len(word) - 1))
    return result


def guide_aliases(graph, query):
    """An alias points to a relevant guide. It never changes execution eligibility."""
    matches = defaultdict(set)
    for key, node in graph["nodes"].items():
        if node["type"] not in {"topic", "guide"}:
            continue
        found = {label for label in node.get("aliases", []) if match(query, normalized(label))}
        if found:
            destinations = node["relations"]["primary"] if node["type"] == "topic" else [key]
            for guide in destinations:
                matches[guide].update(found)
    return matches


def search_sections(graph, query, task, root=ROOT, limit=12):
    query = normalized(query)
    if not query:
        raise ValueError("Query required")
    terms = tokens(query)
    if not terms:
        return []
    aliases = guide_aliases(graph, query)
    rows = []
    frequencies = Counter()
    for key, sections in graph["sections"].items():
        node = graph["nodes"][key]
        lines = (root / node["path"]).read_text(encoding="utf-8").splitlines()
        blocked = incompatibilities(node, task)
        for section in sections:
            heading = tokens(section["title"]) & terms
            start, end = section["start"], section["direct_end"]
            body = [(i, tokens(lines[i-1]) & terms) for i in range(start + 1, end + 1)]
            found = heading.union(*(words for _, words in body))
            frequencies.update(found)
            if found or aliases.get(key):
                rows.append((key, section, lines, heading, body, blocked))

    count = sum(map(len, graph["sections"].values()))
    weights = {t: math.log1p(count / (1 + frequencies[t])) for t in terms}
    hits = []
    for key, section, lines, heading, body, blocked in rows:
        start, end = section["start"], section["direct_end"]
        title_weight = sum(weights[t] for t in sorted(heading))
        line_weight, line = max(
            ((sum(weights[t] for t in sorted(words)), -i) for i, words in body if words),
            default=(0, -start),
        )
        line = -line
        matched_aliases = sorted(aliases.get(key, ()))
        alias_weight = max((len(a) for a in matched_aliases), default=0)
        # Prefer the guide introduction if only its topic alias matched.
        score = (12 + min(alias_weight, 16) if matched_aliases else 0) + 2 * title_weight + line_weight
        if not title_weight and not line_weight and section["level"] != 1:
            continue
        hits.append({"id": key, "section": section["id"], "title": section["title"], "path": graph["nodes"][key]["path"],
                     "start": start, "end": end, "score": round(score, 3), "matched_line": line,
                     "sample": lines[line-1].strip()[:280], "aliases": matched_aliases,
                     "compatible": not blocked, "blocked_reasons": blocked, "selection_required": True})
    return sorted(hits, key=lambda row: (not row["compatible"], -row["score"], row["id"], row["start"]))[:limit]
