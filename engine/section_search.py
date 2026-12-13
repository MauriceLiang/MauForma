"""Rank direct guide sections using their text and the graph's bilingual vocabulary."""
import math
import re
from collections import Counter, defaultdict

from graph import ROOT, incompatibilities, match, normalized

STOP = set("a an the of to on and or i in at for how do does this that is are as with while it what when which who me my we our".split())
WORDS = re.compile(r"[a-z0-9]+|[\u3400-\u9fff]+")
LINK_LABEL = re.compile(r"\[([^\]\n]+)\]\([^\s)]+\)")
INTENT_BREAK = re.compile(
    r"(?=\b(?:but|while|then|also)\b|[。；;！？\n]|[.!?](?=\s)|"
    r"(?:，|,\s*)(?:但|还要|并且|同时|然后|另外|而且|以及|还需|并保留|并支持|and\b))",
    re.IGNORECASE,
)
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


def matching_concepts(graph, query):
    """Surface design vocabulary without inferring permission or applicability."""
    def matches(term):
        term = normalized(term)
        if term.isascii() and re.fullmatch(r"[a-z ]+", term) and len(term) > 3:
            return bool(re.search(r"(?<![a-z0-9])" + re.escape(term) + r"(?:s|ed|ing)?(?![a-z0-9])", query))
        return match(query, term)

    matched = {}
    for concept, entry in graph.get("retrieval_concepts", {}).items():
        cues = next((group for group in entry["cues"] if all(matches(term) for term in group)), None)
        if cues:
            matched[concept] = cues
    return matched


def suggest_intents(query):
    """Preserve contrast and protection wording in tentative query clauses."""
    parts = [part.strip(" ，,。；;.!?！？\n") for part in INTENT_BREAK.split(query.strip())]
    parts = [part for part in parts if part]
    if 2 <= len(parts) <= 6 and all(len(tokens(part)) >= 2 for part in parts):
        return parts
    return []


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
    return graph["revision"], entries


def search_sections(graph, query, task, root=ROOT, limit=12, *, explain=False, lexical_only=False, index=None):
    query = normalized(query)
    if not query:
        raise ValueError("Query required")
    terms = tokens(query)
    if not terms:
        return []
    aliases = guide_aliases(graph, query)
    concepts = defaultdict(list)
    if not lexical_only:
        for concept, cues in matching_concepts(graph, query).items():
            for order, key in enumerate(graph["retrieval_concepts"][concept]["guides"]):
                concepts[key].append((concept, cues, order))
    translated = {term for phrase, words in BILINGUAL_TERMS.items() if phrase in query for term in words} - terms
    terms.update(translated)
    if index is None or index[0] != graph["revision"]:
        index = build_section_index(graph, root)
    _, documents = index
    rows = []
    frequencies = Counter()
    for key, (lines, sections) in documents.items():
        node = graph["nodes"][key]
        blocked = incompatibilities(node, task)
        for section, title_terms, paragraphs in sections:
            section_aliases = [label for label in section.get("aliases", []) if match(query, normalized(label))]
            heading = title_terms & terms
            body = [(i, words & terms) for i, words in paragraphs]
            found = heading.union(*(words for _, words in body))
            frequencies.update(found)
            if found or section_aliases or aliases.get(key) or concepts.get(key):
                rows.append((key, section, lines, heading, body, found, blocked, section_aliases))

    count = sum(map(len, graph["sections"].values()))
    weights = {t: math.log1p(count / (1 + frequencies[t])) * (0.55 if t in translated else 1) for t in terms}
    hits = []
    for key, section, lines, heading, body, found, blocked, section_aliases in rows:
        start, end = section["start"], section["direct_end"]
        title_weight = sum(weights[t] for t in sorted(heading))
        line_weight, line = max(
            ((sum(weights[t] for t in sorted(words)), -i) for i, words in body if words),
            default=(0, -start),
        )
        line = -line
        matched_aliases = sorted(aliases.get(key, ()))
        phrases = [normalized(a) for a in matched_aliases]
        distinct = [a for a in phrases if not any(a != b and a in b for b in phrases)]
        alias_weight = max(map(len, distinct), default=0)
        # Prefer the guide introduction if only its topic alias matched.
        alias_score = 12 + min(alias_weight, 16) + (4 if len(distinct) > 1 else 0) if distinct else 0
        spread = 0.55 * sum(weights[t] for t in sorted(found - heading)) if not lexical_only else 0
        concept_score = max((28 - min(12, 8 * order) + min(7, 2 * len(cues))
                             for _, cues, order in concepts.get(key, [])), default=0)
        score = alias_score + 2 * title_weight + line_weight + spread + concept_score
        if section_aliases:
            score += 16 + min(12, max(map(len, section_aliases)))
        if not title_weight and not line_weight and not section_aliases and section["level"] != 1:
            continue
        hits.append({"id": key, "section": section["id"], "title": section["title"], "path": graph["nodes"][key]["path"],
                     "start": start, "end": end, "score": round(score, 3), "matched_line": line,
                     "sample": lines[line-1].strip()[:280], "aliases": sorted(set(matched_aliases + section_aliases)),
                     "compatible": not blocked, "blocked_reasons": blocked, "selection_required": True})
        if explain:
            hits[-1]["ranking"] = {"heading": round(2 * title_weight, 3), "best_line": round(line_weight, 3),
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
    # Compatible results still precede blocked ones in both passes.
    return sorted(primary + secondary, key=lambda row: not row["compatible"])[:limit]


def search_intents(graph, query, intents, task, root=ROOT, limit=12, *, explain=False, index=None):
    """Keep independently phrased intents visible alongside the original request."""
    if index is None or index[0] != graph["revision"]:
        index = build_section_index(graph, root)
    groups = [{"query": text, "sections": search_sections(graph, text, task, root, limit=3, index=index, explain=explain)}
              for text in dict.fromkeys(intents)]
    full_request = search_sections(graph, query, task, root, limit, index=index, explain=explain)
    combined = {}
    # Give the first relevant result in each intent a place before deeper
    # matches compete with the ranking from the full request.
    for rank in range(3):
        for group in groups:
            if rank < len(group["sections"]):
                row = group["sections"][rank]
                combined.setdefault(row["id"], row)
    for row in full_request:
        combined.setdefault(row["id"], row)
    ranked = sorted(combined.values(), key=lambda row: not row["compatible"])
    return {"query": query, "intents": groups, "combined": ranked[:limit]}


def focus_sections(graph, query, task, *, guide_lines=None, intents=(), explain=False):
    """Offer at most three chapters. Keep unrepresented clauses visible to the caller."""
    index = build_section_index(graph, guide_lines=guide_lines)
    clauses = list(dict.fromkeys(intents or suggest_intents(query)))
    if clauses:
        results = search_intents(graph, query, clauses, task, index=index, explain=explain)
        groups = results["intents"]
        candidates = results["combined"]
    else:
        candidates = search_sections(graph, query, task, index=index, explain=explain)
        groups = [{"query": query, "sections": candidates[:3]}]

    # A heading within a guide can answer a different question than its sibling.
    # Preserve those distinctions before filling spare slots from the request.
    chosen = {}
    unmatched = []
    blocked = {}
    for group in groups:
        hits = group["sections"]
        for hit in hits:
            if not hit["compatible"]:
                blocked[hit["id"]] = hit["blocked_reasons"]
        best = next((hit for hit in hits if hit["compatible"]), None)
        if best is None:
            unmatched.append(group["query"])
            continue
        key = best["id"], best["section"]
        if len(chosen) >= 3 and key not in chosen:
            unmatched.append(group["query"])
            continue
        chosen.setdefault(key, best)
    for row in candidates:
        if len(chosen) >= 3:
            break
        if row["compatible"] and all(key[0] != row["id"] for key in chosen):
            chosen[row["id"], row["section"]] = row

    fields = ("id", "section", "title", "path", "matched_line", "ranking")
    return {"query": query, "proposed_clauses": [] if intents else clauses,
            "selection_required": True, "unrepresented": unmatched, "blocked_guides": blocked,
            "suggestions": [{key: row[key] for key in fields if key in row} for row in chosen.values()]}
