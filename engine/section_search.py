"""Rank direct guide sections using their text and the graph's bilingual vocabulary."""
import math
import re
from collections import defaultdict
from functools import lru_cache

from graph import ROOT, incompatibilities, normalized
from relevance import FacetIndex, clauses, cover, separate_effects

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


def matching_concepts(graph, query):
    """Surface design vocabulary without inferring permission or applicability."""
    matched = {}
    for concept, entry in graph.get("retrieval_concepts", {}).items():
        cues = next((group for group in entry["cues"] if all(_pattern(term, True).search(query) for term in group)), None)
        if cues:
            matched[concept] = cues
    return matched


def suggest_intents(query):
    """Preserve contrast and protection wording in tentative query clauses."""
    return clauses(query)


def build_section_index(graph, root=ROOT, *, guide_lines=None):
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
    return graph["revision"], entries, postings, FacetIndex(graph), chapter_aliases


def _rank(graph, query, task, index, *, explain, lexical_only=False):
    query = normalized(query)
    if not query:
        raise ValueError("Query required")
    terms = tokens(query)
    if not terms:
        return [], {}
    aliases = guide_aliases(graph, query)
    concepts = defaultdict(list)
    if not lexical_only:
        for concept, cues in matching_concepts(graph, query).items():
            for order, key in enumerate(graph["retrieval_concepts"][concept]["guides"]):
                concepts[key].append((concept, cues, order))
    translated = {term for phrase, words in BILINGUAL_TERMS.items() if phrase in query for term in words} - terms
    terms.update(translated)
    _, documents, postings, facets, chapter_aliases = index
    matches, profiles = ({}, {}) if lexical_only else facets.evidence(query)
    pool = defaultdict(set)
    for term in terms:
        for key, number in postings.get(term, ()):
            pool[key].add(number)
    matched_sections = {}
    for key, number, labels in chapter_aliases:
        matched = [label for label in labels if _pattern(label).search(query)]
        if matched:
            pool[key].add(number)
            matched_sections[key, number] = matched
    for key in aliases.keys() | concepts.keys() | profiles.keys():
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
            rows.append((key, section, lines, heading, body, found, blocked, section_aliases))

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
        concept_score = max((28 - min(12, 8 * order) + min(7, 2 * len(cues))
                             for _, cues, order in concepts.get(key, [])), default=0)
        strength, direct, supporting = profiles.get(key, (0, set(), set()))
        # An identified concept or precise API name carries more information than
        # several correlated topic hints (e.g. layout + row + column).
        if not lexical_only:
            concept_score *= 1.2
            alias_score += max(0, min(alias_weight - 5, 10))
        evidence = {("facet", k): 7 / math.sqrt(len(direct)) for k in sorted(direct)}
        evidence.update({("concept", name): 14 if order == 0 else 7
                         for name, _, order in concepts.get(key, [])})
        features[key] = evidence
        signals[key] = matched_aliases, alias_score, concept_score, strength, direct, supporting

    for key, section, lines, heading, body, found, blocked, section_aliases in rows:
        start, end = section["start"], section["direct_end"]
        matched_aliases, alias_score, concept_score, strength, direct, supporting = signals[key]
        bonus = facets.heading_bonus(key, section, direct, supporting) if direct else 0
        if not heading and not body and not bonus and not section_aliases and section["level"] != 1:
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
        score = alias_score + lexical + concept_score + strength + bonus
        section_bonus = 16 + min(12, max(map(len, section_aliases))) if section_aliases else 0
        score += section_bonus
        hits.append({"id": key, "section": section["id"], "title": section["title"], "path": graph["nodes"][key]["path"],
                     "start": start, "end": end, "score": round(score, 3), "matched_line": line,
                     "sample": lines[line-1].strip()[:280], "aliases": sorted(set(matched_aliases + section_aliases)),
                     "compatible": not blocked, "blocked_reasons": blocked, "selection_required": True})
        if explain:
            hits[-1]["ranking"] = {"heading": round(2 * title_weight, 3),
                                   "lexical": round(lexical, 3), "alias_bonus": alias_score + section_bonus,
                                   "facet_bonus": strength + bonus,
                                   "responsibilities": sorted(direct), "context": sorted(supporting),
                                   "cues": {k: sorted(matches[k]) for k in sorted(direct | supporting)}, "best_line": round(line_weight, 3),
                                   "section_coverage": round(spread, 3), "concept_bonus": concept_score,
                                   "concepts": [{"id": name, "cues": cues} for name, cues, _ in concepts.get(key, [])]}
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


def _retrieve(graph, query, task, index, intents, limit, explain, lexical_only=False, *, explicit=False):
    if not query.strip():
        raise ValueError("Query required")
    positive, guards = (query, []) if lexical_only else separate_effects(query)
    if not tokens(positive) and guards:
        return [], [], guards
    full, features = _rank(graph, positive, task, index, explain=explain, lexical_only=lexical_only)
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
            ranked, _ = _rank(graph, intent, task, index, explain=explain)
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
            vote = min(40, peak) if explicit else min(20, peak * .35)
            features.setdefault(key, {})[("clause", text)] = vote * hit["score"] / peak
    diagnostics = {} if explain else None
    selected = cover(first, relevance, features, min(3, limit), diagnostics)
    result = [first[key] for key in selected]
    if explain:
        for hit in result:
            hit["ranking"].update(diagnostics[hit["id"]])
            hit["ranking"]["excluded_effects"] = guards
            hit["ranking"]["covered_clauses"] = [k[1] for k in features[hit["id"]] if k[0] == "clause"]
    # Keep alternate chapters behind distinct guides even after substitution.
    seen = {(hit["id"], hit["section"]) for hit in result}
    extra = [hit for hit in full if (hit["id"], hit["section"]) not in seen]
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


def focus_sections(graph, query, task, *, guide_lines=None, intents=(), explain=False, index=None):
    """Project the shared ranking into a small, auditable reading queue."""
    if index is None or index[0] != graph["revision"]:
        index = build_section_index(graph, guide_lines=guide_lines)
    parts = list(dict.fromkeys(intents or suggest_intents(query)))
    rows, groups, guards = _retrieve(graph, query, task, index, parts, 12, explain, explicit=bool(intents))
    if not groups and (rows or not guards):
        groups = [{"query": query, "sections": rows[:3]}]
    chosen = {}
    blocked = {}
    for row in rows:
        if not row["compatible"]:
            blocked[row["id"]] = row["blocked_reasons"]
        elif len(chosen) < 3 and row["score"] >= 6:
            chosen.setdefault(row["id"], row)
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
    return {"query": query, "proposed_clauses": [] if intents else parts, "coverage": coverage,
            "excluded_effects": guards, "unrepresented_reasons": reasons,
            "selection_required": True, "unrepresented": unmatched, "blocked_guides": blocked,
            "suggestions": [{key: row[key] for key in fields if key in row} for row in chosen.values()]}
