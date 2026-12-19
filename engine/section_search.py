"""Rank direct guide sections using their text and the graph's bilingual vocabulary."""
import math
import re
from collections import defaultdict, namedtuple
from functools import lru_cache

from graph import ROOT, incompatibilities, normalized
from topic_search import TopicIndex
from outcomes import chapter_options, plan_outcomes, locate_outcomes
from relevance import FacetIndex, clauses, rerank, separate_effects

STOP = set("a an the of to on and or i in at for how do does this that is are as with while it what when which who me my we our you your can could would should please help need want".split())
WORDS = re.compile(r"[a-z0-9]+|[\u3400-\u9fff]+")
LINK_LABEL = re.compile(r"\[([^\]\n]+)\]\([^\s)]+\)")
BILINGUAL_TERMS = {
    "标签": ("label",), "控件": ("control",), "按钮": ("button",),
    "焦点": ("focus",), "键盘": ("keyboard",), "菜单": ("menu",), "弹层": ("popup",),
    "下拉": ("select", "dropdown"), "表单": ("form",), "保存": ("save",), "提交": ("submit",),
    "主题": ("theme",), "品牌": ("brand",), "对比度": ("contrast",), "颜色": ("color",),
    "间距": ("spacing",), "布局": ("layout",), "表格": ("table",), "图表": ("chart",),
    "滚动": ("scroll",), "视口": ("viewport",), "溢出": ("overflow",),
    "动画": ("animation",), "动效": ("motion",), "过渡": ("transition",),
    "对齐": ("align", "alignment"), "数据": ("data",), "缺失": ("missing",),
    "加载": ("loading",), "错误": ("error",), "来源": ("source",),
    "焦点恢复": ("restore", "focus"), "返回": ("back",), "筛选": ("filter",),
    "选中": ("selected",), "历史记录": ("history",), "原生": ("native",),
    "缩放": ("zoom",), "遮挡": ("overlap",), "裁切": ("clipping",), "窄屏": ("narrow",),
    "手机": ("mobile",), "行高": ("line", "height"), "字号": ("font", "size"),
    "排版": ("typography",), "字重": ("weight",), "层级": ("hierarchy",),
    "引用": ("citation", "evidence"), "表头": ("header",),
    "验证": ("validation",), "失败": ("failure",), "恢复": ("recovery",),
    "打断": ("interruption",), "速度": ("velocity",), "位移": ("position",),
    "重叠": ("overlap",), "对话框": ("dialog",), "读屏": ("screen", "reader"),
    "导航": ("navigation",), "侧栏": ("sidebar",), "路由": ("route",), "重试": ("retry",),
}


def tokens(text):
    result = set()
    for word in WORDS.findall(normalized(text)):
        if word.isascii():
            if len(word) > 1 and word not in STOP:
                result.add(word)
        else:
            result.update(word[i:i + 2] for i in range(len(word) - 1))
    return result


@lru_cache(maxsize=4096)
def _pattern(label, inflections=False):
    """Only cache catalog text. Query contents stay local to a request."""
    term = normalized(label)
    if not term.isascii():
        return re.compile(re.escape(term))
    suffix = r"(?:s|ed|ing)?" if inflections and len(term) > 3 and re.fullmatch("[a-z ]+", term) else ""
    return re.compile(r"(?<![a-z0-9])" + re.escape(term) + suffix + r"(?![a-z0-9])")


def guide_aliases(graph, query):
    """An alias points to a relevant guide. It never changes execution eligibility."""
    matches = defaultdict(set)
    for key, node in graph["nodes"].items():
        if node["type"] not in {"topic", "guide"}:
            continue
        found = {label for label in node.get("aliases", []) if _pattern(label).search(query)}
        if found:
            destinations = node["relations"]["primary"] if node["type"] == "topic" else [key]
            for guide in destinations:
                matches[guide].update(found)
    return matches


def decision_catalog(graph):
    """Compact meanings for the caller. Guide IDs and ranking stay internal."""
    return {key: entry["purpose"] for key, entry in sorted(graph["retrieval_concepts"].items())
            if "purpose" in entry}


SectionIndex = namedtuple("SectionIndex", "revision documents postings facets chapter_aliases concepts topics")
SENTENCE = re.compile(r"[。；;！？!?\n]|\.\s")


class ConceptIndex:
    """Index cue candidates by first character. Only catalog text is cached."""

    def __init__(self, graph):
        self.entries = {key: entry for key, entry in graph.get("retrieval_concepts", {}).items()
                        if not entry.get("manual")}
        self.starts = defaultdict(dict)
        for entry in self.entries.values():
            for group in [*entry["cues"], entry.get("terms", [])]:
                for term in group:
                    self.starts[normalized(term)[0]][term] = _pattern(term, True)

    def find(self, query, matches):
        parts = SENTENCE.split(query)
        positions = defaultdict(set)
        for index, part in enumerate(parts):
            for char in set(part) & self.starts.keys():
                for term, pattern in self.starts[char].items():
                    if pattern.search(part):
                        positions[term].add(index)
        for name, entry in self.entries.items():
            # Require a joint cue to occur in the same sentence, without
            # accidentally joining unrelated goals across a refusal.
            cues = next((group for group in entry["cues"]
                         if all(term in positions for term in group)
                         and set.intersection(*(positions[term] for term in group))), None)
            if cues:
                yield name, cues, "cue"
                continue
            anchor = next((term for term in entry.get("terms", ()) if term in positions), None)
            if anchor:
                yield name, [anchor], "term"
                continue
            for left, right in entry.get("facets", ()):
                if left not in matches or right not in matches:
                    continue
                # An ambiguous occurrence cannot corroborate itself.
                pair = next(((x, y) for x in sorted(matches[left]) for y in sorted(matches[right])
                             if x != y and any(x in part and y in part for part in parts)), None)
                if pair:
                    yield name, list(pair), "pair"
                    break


def suggest_intents(query):
    """Preserve contrast and protection wording in tentative query clauses."""
    return clauses(query)


def build_section_index(graph, root=ROOT, *, guide_lines=None, semantic=None):
    """Build the reusable lexical view of one compiled graph in this process."""
    entries = {}
    for key, sections in graph["sections"].items():
        lines = (guide_lines[key] if guide_lines is not None else
                 (root / graph["nodes"][key]["path"]).read_text(encoding="utf-8").splitlines())
        line_terms = [tokens(LINK_LABEL.sub(r"\1", line)) for line in lines]
        entries[key] = (lines, [(section, tokens(section["title"]),
                                [(n, line_terms[n - 1]) for n in range(section["start"] + 1, section["direct_end"] + 1)])
                               for section in sections])
    postings = defaultdict(list)
    chapter_aliases = []
    for key, (_, sections) in entries.items():
        for i, (section, heading, lines) in enumerate(sections):
            if section.get("aliases"):
                chapter_aliases.append((key, i, section["aliases"]))
            for term in heading.union(*(words for _, words in lines)):
                postings[term].append((key, i))
    return SectionIndex(graph["revision"], entries, postings, FacetIndex(graph), chapter_aliases, ConceptIndex(graph), TopicIndex(graph, semantic))


def _rank(graph, query, task, index, *, explain, lexical_only=False, decisions=(), vectors=None, focused=False):
    query = normalized(query)
    if not query:
        raise ValueError("Query required")
    terms = tokens(query)
    if not terms and not decisions:
        return [], {}
    aliases = guide_aliases(graph, query)
    concepts = defaultdict(list)
    documents, postings, facets = index.documents, index.postings, index.facets
    matches, profiles = ({}, {}) if lexical_only else facets.evidence(query)
    if not lexical_only:
        for concept, cues, kind in index.concepts.find(query, matches):
            for order, key in enumerate(graph["retrieval_concepts"][concept]["guides"]):
                concepts[key].append((concept, cues, order, kind))
    decision_terms = defaultdict(set)
    for name in decisions:
        entry = graph["retrieval_concepts"][name]
        key = entry["guides"][0]
        decision_terms[key].update(tokens(entry["purpose"]))
        concepts[key].append((name, [], 0, "decision"))
    translated = {term for phrase, words in BILINGUAL_TERMS.items() if phrase in query for term in words} - terms
    terms.update(translated)
    # Score chapter-specific evidence only at the chapter it describes.
    # Multiple correlated descriptions cannot stack votes for their parent.
    topics = {} if lexical_only else index.topics.search(query, vectors)
    grounded = index.topics.grounded(query) if focused else {}
    topic_guides = {owner for owner, _ in grounded} | {address.partition("#")[0] for address in topics}
    pool = defaultdict(set)
    for term in terms:
        for key, number in postings.get(term, ()):
            pool[key].add(number)
    matched_sections = {}
    for key, number, labels in index.chapter_aliases:
        matched = [label for label in labels if _pattern(label).search(query)]
        if matched:
            pool[key].add(number)
            matched_sections[key, number] = matched
    for key in aliases.keys() | concepts.keys() | profiles.keys() | topic_guides:
        if key in documents:
            # A conceptual match may have no literal words in the English text.
            pool[key].update(range(len(documents[key][1])))
    count = sum(map(len, graph["sections"].values()))
    weights = {}
    for term in terms:
        weight = math.log1p(count / (1 + len(postings.get(term, ()))))
        if not lexical_only and not term.isascii():
            # A Han bigram occurring in just one translated manual is not rare
            # design terminology. Never let language scarcity determine rank.
            weight = min(1.6, weight)
        weights[term] = weight * (0.55 if term in translated else 1)
    rows = []
    for key in sorted(pool):
        lines, sections = documents[key]
        blocked = incompatibilities(graph["nodes"][key], task)
        for number in sorted(pool[key]):
            section, title_terms, paragraphs = sections[number]
            section_aliases = matched_sections.get((key, number), [])
            heading = title_terms & terms
            body = [(i, words & terms) for i, words in paragraphs if not words.isdisjoint(terms)]
            found = heading.union(*(words for _, words in body))
            rows.append((key, section, lines, title_terms, heading, body, found, blocked, section_aliases))

    features = {}
    hits = []
    signals = {}
    for key in pool:
        matched_aliases = sorted(aliases.get(key, ()))
        phrases = [normalized(a) for a in matched_aliases]
        distinct = [a for a in phrases if not any(a != b and a in b for b in phrases)]
        alias_weight = max(map(len, distinct), default=0)
        # Prefer the guide introduction if only its topic alias matched.
        alias_score = 12 + min(alias_weight, 16) + (4 if len(distinct) > 1 else 0) if distinct else 0
        # A single anchor already present as an alias is not a second strong
        # signal. A joint cue is stronger than an inferred pair of facets.
        concept_score = 0
        for _, cues, order, kind in concepts.get(key, []):
            if kind == "cue":
                weight = 42 + min(16, 8 * len(cues))
            elif kind == "term":
                weight = 10 if distinct else 21
            elif kind == "pair":
                weight = 12
            else:
                weight = 10  # A caller decision with no literal match.
            concept_score = max(concept_score, weight / (1 + order))
        strength, direct, supporting = profiles.get(key, (0, set(), set()))
        # An identified concept or precise API name carries more information than
        # several correlated topic hints (e.g. layout + row + column).
        if not lexical_only:
            concept_score *= 1.2
            alias_score += max(0, min(alias_weight - 5, 10))
        # Different facets may be aliases of a single mention. Share its
        # contribution among guides, even when their facet names differ.
        anchors = sorted({term for name in direct for term in matches[name]})
        evidence = {("signal", term): 9 / math.sqrt(len(anchors)) for term in anchors}
        evidence.update({("concept", name): (7 if kind == "pair" else 14) / (order + 1)
                         for name, _, order, kind in concepts.get(key, [])})
        features[key] = evidence
        signals[key] = matched_aliases, alias_score, concept_score, strength, direct, supporting

    for key, section, lines, title_terms, heading, body, found, blocked, section_aliases in rows:
        start, end = section["start"], section["direct_end"]
        matched_aliases, alias_score, concept_score, strength, direct, supporting = signals[key]
        bonus = facets.heading_bonus(key, section, direct, supporting) if direct else 0
        chapter = topics.get(key + "#" + section["id"])
        topical, aligned, similarity = max(topics.get(key, (0, (), 0)),
                                           chapter or (0, (), 0), key=lambda item: item[0])
        if (alias_score or concept_score) and aligned and not similarity:
            # Avoid paying twice for the same dictionary match.
            topical *= .65
        heading_match = min(5, 2 * len(index.topics.titles[key, section["id"]].intersection(aligned)))
        decision_bonus = min(9, 3 * len(title_terms & decision_terms[key])) if key in decision_terms else 0
        anchors = grounded.get((key, section["id"]), {})
        # A chapter can be grounded in the reader's language even when
        # its English heading and prose have no direct lexical match.
        if not (chapter or anchors or heading or body or bonus or decision_bonus
                or heading_match or section_aliases or section["level"] == 1):
            continue
        title_weight = sum(weights[t] for t in sorted(heading))
        line_weight, line = max(
            ((sum(weights[t] for t in sorted(words)), -i) for i, words in body if words),
            default=(0, -start),
        )
        line = -line
        spread = 0.55 * sum(weights[t] for t in sorted(found - heading)) if not lexical_only else 0
        lexical = 2 * title_weight + line_weight + spread
        if not lexical_only:
            # Bound the vote from incidental words in long requests.
            lexical = 34 * math.tanh(lexical / 34)
        score = alias_score + lexical + concept_score + strength + bonus + decision_bonus + topical + heading_match
        section_bonus = 16 + min(12, max(map(len, section_aliases))) if section_aliases else 0
        if not lexical_only and any(re.search(r"[a-z][A-Z]|[a-z]_[a-z]", label) for label in matched_aliases + section_aliases):
            # A specifically named API is stronger than its surrounding framework.
            section_bonus += 15
        # A chapter alias can be the same evidence as a decision anchor.
        # Keep the chapter preference, but do not add two full votes.
        if section_bonus and not lexical_only:
            matched = {normalized(alias) for alias in section_aliases}
            if any(kind == "term" and normalized(cues[0]) in matched
                   for _, cues, _, kind in concepts.get(key, [])):
                section_bonus = max(2, section_bonus - concept_score)
        score += section_bonus
        # Diffuse singleton cues should not overwhelm an explicit responsibility.
        mass = sum(anchors.values())
        support = 35 * math.tanh(mass / 2) * min(1, mass)
        score += support
        hits.append({"id": key, "section": section["id"], "title": section["title"], "path": graph["nodes"][key]["path"],
                     "start": start, "end": end, "score": round(score, 3), "matched_line": line,
                     "sample": lines[line-1].strip()[:280], "aliases": sorted(set(matched_aliases + section_aliases)),
                     "compatible": not blocked, "blocked_reasons": blocked, "selection_required": True})
        if explain:
            hits[-1]["ranking"] = {"heading": round(2 * title_weight, 3),
                                   "chapter_terms": list(anchors), "chapter_bonus": round(support, 3),
                                   "lexical": round(lexical, 3), "alias_bonus": alias_score + section_bonus,
                                   "topic_evidence": {"terms": aligned, "similarity_bonus": similarity,
                                                      "total": round(topical + heading_match, 3)},
                                   "facet_bonus": strength + bonus, "decision_heading": decision_bonus,
                                   "responsibilities": sorted(direct), "context": sorted(supporting),
                                   "cues": {k: sorted(matches[k]) for k in sorted(direct | supporting)}, "best_line": round(line_weight, 3),
                                   "section_coverage": round(spread, 3), "concept_bonus": concept_score,
                                   "concepts": [{"id": name, "cues": cues, "source": kind}
                                                for name, cues, _, kind in concepts.get(key, [])]}
    # Show the best matching section of each guide before returning additional
    # sections from a guide, so a single long document cannot fill the result.
    def priority(row):
        # Break lexical ties using guide ownership and local precision before
        # falling back to a stable ID. Examples often repeat general UI terms.
        links = graph.get("backlinks", {}).get(row["id"], ())
        owned = any(edge["relation"] in {"primary", "requires"} for edge in links)
        return (not row["compatible"], -row["score"], not owned,
                len(row["sample"]), row["id"], row["start"])

    ranked = sorted(hits, key=priority)
    seen = set()
    primary, secondary = [], []
    for hit in ranked:
        destination = secondary if hit["id"] in seen else primary
        destination.append(hit)
        seen.add(hit["id"])
    return sorted(primary + secondary, key=lambda row: not row["compatible"]), features


def _representatives(hits):
    """Keep plausible alternatives. A stray body word cannot stand in for a task."""
    if not hits or not hits[0]["compatible"]:
        return []
    return [hit for hit in hits if hit["compatible"] and hit["score"] >= max(6, .60 * hits[0]["score"])]


def _retrieve(graph, query, task, index, intents, limit, explain, lexical_only=False, *, explicit=False, decisions=(), focused=False):
    if not query.strip():
        raise ValueError("Query required")
    positive, guards = (query, []) if lexical_only else separate_effects(query)
    if not tokens(positive) and guards:
        return [], [], guards
    if guards and not explicit:
        # A refusal can split a single positive request into two strings.
        # Recompute clauses on the remaining text so the sole positive span
        # does not receive an extra vote for the artificial split.
        positive = positive.strip(" ;；")
        intents = suggest_intents(positive)
    vectors = {}
    if not lexical_only and index.topics.semantic is not None:
        texts = [positive] + [separate_effects(text)[0] for text in intents]
        vectors = index.topics.semantic.search(list(dict.fromkeys(texts)))
    full, features = _rank(graph, positive, task, index, explain=explain, lexical_only=lexical_only,
                           decisions=decisions, vectors=vectors.get(positive), focused=focused)
    if lexical_only:
        return full[:limit], [], guards
    # Whole-request evidence remains authoritative for cross-clause relationships.
    # Each clause adds a bounded vote instead of reserving a slot by position.
    first = {}
    for hit in full:
        if hit["compatible"]:
            first.setdefault(hit["id"], hit)
    relevance = {key: row["score"] for key, row in first.items()}
    groups = []
    voted = set()
    for text in dict.fromkeys(intents):
        intent, excluded = separate_effects(text)
        if not intent.strip() or (excluded and not tokens(intent)):
            continue
        if normalized(intent) in voted:
            continue
        voted.add(normalized(intent))
        if normalized(intent) == normalized(positive):
            top = full[:3]
        else:
            ranked, _ = _rank(graph, intent, task, index, explain=explain, vectors=vectors.get(intent), focused=focused)
            top = ranked[:3]
        group = {"query": text, "sections": top}
        groups.append(group)
        for hit in _representatives(top):
            peak = top[0]["score"]
            key = hit["id"]
            # Prefer the actual matched section for a separately specified
            # intent if the full query found only an incidental chapter.
            weight = 1 if explicit else .85
            if hit["score"] * weight > relevance.get(key, 0):
                first[key] = hit
                relevance[key] = hit["score"] * weight
            # A supplied goal is more informative than a punctuation split.
            vote = min(40, peak) if explicit else min(24, max(0, peak - 12) * .55)
            features.setdefault(key, {})[("clause", text)] = vote * (hit["score"] / peak) ** 2
    if focused:
        # Only the final representative can claim coverage. Discount short
        # isolated cues unless the topic or another term corroborates them.
        topic_matches = index.topics.search(positive)
        for (owner, sid), anchors in index.topics.grounded(positive).items():
            if (owner not in first or first[owner]["section"] != sid
                    or sum(anchors.values()) < 1):
                continue
            for term, weight in anchors.items():
                isolated = len(anchors) == 1 and owner + "#" + sid not in topic_matches
                discount = .35 if isolated and len(term) <= 2 else 1
                features.setdefault(owner, {})["word", term] = 38 * weight * discount
    # If two semantic results are grounded by the same words, part of
    # their evidence belongs to that shared span. Pay it just once across
    # the reading batch. Unanchored vectors cannot claim a source span.
    if vectors:
        evidence = index.topics.search(positive, vectors.get(positive))
        for key, row in first.items():
            address = key + "#" + row["section"]
            topical, terms, similarity = evidence.get(address, evidence.get(key, (0, (), 0)))
            if terms and similarity:
                shared = min(relevance[key], topical, similarity) / 2
                relevance[key] -= shared
                for term in terms:
                    features.setdefault(key, {})[("topic", term)] = shared / len(terms)
    if not explicit:
        # Fragment count is not intent count. Bound aggregate support from
        # clauses and avoid giving repeated descriptions independent seats.
        for aspects in features.values():
            total = sum(v for (kind, _), v in aspects.items() if kind == "clause")
            if total > 28:
                for aspect in aspects:
                    if aspect[0] == "clause":
                        aspects[aspect] *= 28 / total
    diagnostics = {} if explain else None
    preferred = [graph["retrieval_concepts"][name]["guides"][0] for name in decisions]
    selected = rerank(first, relevance, features, min(3, limit), diagnostics, preferred=preferred)
    result = [first[key] for key in selected]
    if explain:
        for hit in result:
            hit["ranking"].update(diagnostics[hit["id"]])
            hit["ranking"]["excluded_effects"] = guards
            hit["ranking"]["covered_clauses"] = [k[1] for k in features[hit["id"]] if k[0] == "clause"]
    # Keep alternate chapters behind distinct guides even after substitution.
    seen = {(hit["id"], hit["section"]) for hit in result}
    # A local-only candidate outside the reading budget stays discoverable.
    seen_guides = {row["id"] for row in full}
    extra = [row for key, row in first.items() if key not in selected and key not in seen_guides]
    extra.extend(hit for hit in full if (hit["id"], hit["section"]) not in seen)
    result.extend(sorted(extra, key=lambda h: (not h["compatible"], h["id"] in selected)))
    return result[:limit], groups, guards


def search_sections(graph, query, task, root=ROOT, limit=12, *, explain=False, lexical_only=False, index=None):
    if index is None or index[0] != graph["revision"]:
        index = build_section_index(graph, root)
    intents = [] if lexical_only else suggest_intents(query)
    return _retrieve(graph, query, task, index, intents, limit, explain, lexical_only)[0]


def search_intents(graph, query, intents, task, root=ROOT, limit=12, *, explain=False, index=None, explicit=True):
    if index is None or index[0] != graph["revision"]:
        index = build_section_index(graph, root)
    rows, groups, guards = _retrieve(graph, query, task, index, intents, limit, explain, explicit=explicit)
    combined = {}
    for hit in rows:
        combined.setdefault(hit["id"], hit)
    return {"query": query, "intents": groups, "combined": list(combined.values()),
            "excluded_effects": guards}


def excluded_decisions(graph, query, index):
    """Apply the same refusal boundary to discovery and explicit choices."""
    positive, refusals = separate_effects(query)
    if not refusals:
        return set()

    def detected(text):
        clean = normalized(text)
        matches = index.facets.extract(clean)
        return {name for name, _, _ in index.concepts.find(clean, matches)}

    entries = graph["retrieval_concepts"]
    refused = detected(" ; ".join(refusals))
    allowed = detected(positive)
    # A different label for the same responsibility must not reopen
    # a refused effect. Keep distinct positive tasks in that guide.
    denied = {entries[name]["guides"][0] for name in refused}
    denied -= {entries[name]["guides"][0] for name in allowed}
    return (refused - allowed) | {name for name, entry in entries.items() if entry["guides"][0] in denied}


def focus_sections(graph, query, task, *, guide_lines=None, intents=(), decisions=(), goals=(), explain=False, index=None):
    """Project the shared ranking into a small, auditable reading queue."""
    if index is None or index[0] != graph["revision"]:
        index = build_section_index(graph, guide_lines=guide_lines)
    if goals and (intents or decisions):
        raise ValueError("Use goals separately from intents and decisions")
    decisions = list(dict.fromkeys(decisions))
    if decisions:
        unknown = set(decisions) - decision_catalog(graph).keys()
        if unknown:
            raise ValueError("Unknown decision: " + ", ".join(sorted(unknown)))
        if len(decisions) > 3:
            raise ValueError("Focus accepts at most three distinct decisions per batch")
    excluded = excluded_decisions(graph, query, index) if decisions or goals else set()
    if goals:
        decisions, assignments, unused = plan_outcomes(graph, query, goals, task, excluded)
    active = separate_effects(query)[0].strip(" ;；")
    parts = list(dict.fromkeys(intents or suggest_intents(active)))
    rows, groups, guards = _retrieve(graph, query, task, index, parts, 12, explain,
                                     explicit=bool(intents), decisions=[d for d in decisions if d not in excluded],
                                     focused=not (goals or intents or decisions))
    if not groups and (rows or not guards):
        groups = [{"query": active if guards else query, "sections": rows[:3]}]
    chosen = {}
    blocked = {}
    for row in rows:
        if not row["compatible"]:
            blocked[row["id"]] = row["blocked_reasons"]
        elif len(chosen) < 3 and row["score"] >= 6:
            chosen.setdefault(row["id"], row)
    resolved = {}
    for name in decisions:
        key = graph["retrieval_concepts"][name]["guides"][0]
        reasons = incompatibilities(graph["nodes"][key], task)
        if reasons:
            blocked[key] = reasons
        resolved[name] = key if key in chosen and name not in excluded else None
    unmatched, coverage, reasons = [], [], {}
    for group in groups:
        hits = group["sections"]
        for hit in hits:
            if not hit["compatible"]:
                blocked[hit["id"]] = hit["blocked_reasons"]
        plausible = _representatives(hits)
        match_row = next((h for h in plausible if h["id"] in chosen), None)
        if match_row is None:
            unmatched.append(group["query"])
            if plausible:
                reason = "outside-budget"
            elif not hits:
                reason = "no-match"
            elif not hits[0]["compatible"]:
                reason = "incompatible"
            else:
                reason = "weak-match"
            reasons[group["query"]] = reason
        else:
            coverage.append({"clause": group["query"], "id": match_row["id"], "section": match_row["section"]})
    fields = ("id", "section", "title", "path", "matched_line", "ranking")
    audit = {}
    if goals:
        # Force preferences only on the full request. A chosen guide must
        # still earn a section match using the user's own words alone.
        quotes = list(dict.fromkeys(row["quote"] for row in assignments if row["status"] == "pending"))
        semantic = index.topics.semantic
        vectors = semantic.search(quotes) if quotes and semantic is not None else {}
        independent = {text: _rank(graph, text, task, index, explain=False,
                                   vectors=vectors.get(text))[0] for text in quotes}
        review = locate_outcomes(assignments, chosen.values(), independent)
        audit = {"goals": assignments, "needs_review": review, "unassigned_text": unused,
                 "chapter_options": chapter_options(graph, assignments, review)}
    return {"query": query, **audit, **({"decisions": resolved} if decisions else {}),
            "proposed_clauses": [] if intents else parts, "coverage": coverage,
            "excluded_effects": guards, "unrepresented_reasons": reasons,
            "selection_required": True, "unrepresented": unmatched, "blocked_guides": blocked,
            "suggestions": [{key: row[key] for key in fields if key in row} for row in chosen.values()]}
