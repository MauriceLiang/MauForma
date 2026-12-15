"""Find inspectable chapter choices before asking the reader for stable keys."""
from evidence import _best_passages, _passages, _prose, _windows
from outcomes import plan_outcomes
from relevance import separate_effects
from section_search import _rank, excluded_decisions
from topic_search import features


def _channel(hits, eligible):
    """Normalize within a single query. Guide-wide hits cannot claim a chapter."""
    scores = {(hit["id"], hit["section"]): hit["score"] for hit in hits
              if hit["compatible"] and hit["score"] >= 6
              and (hit["id"], hit["section"]) in eligible}
    peak = max(scores.values(), default=1)
    return {key: value / peak for key, value in scores.items()}


def _choices(scores, passages, sections, handles, lines, graph):
    # A long manual cannot monopolize the choices for one need.
    choices = []
    seen = set()
    for owner, sid in sorted(scores, key=lambda k: (-scores[k], k)):
        if owner in seen:
            continue
        key = owner, sid
        section = sections[key]
        if key in passages:
            _, _, line, text = passages[key]
        else:
            body = _prose(lines[owner], section["start"], section["direct_end"])
            line, text = next(body, (None, None))
            if line is None:
                continue
            text = next(_windows(text))
        seen.add(owner)
        choices.append({"key": handles[owner] + "#" + sid,
                        "source": f"{graph['nodes'][owner]['path']}#L{line}", "text": text})
        if len(choices) == 3:
            break
    return choices


def discover(graph, query, needs, task, index, lines):
    """Keep the request authoritative. A paraphrase is a second search, never a goal."""
    if not 1 <= len(needs) <= 3:
        raise ValueError("Supply one to three needs per batch")
    _, goals, unused = plan_outcomes(graph, query, [("?", quote) for quote, _ in needs], task, set())
    excluded = excluded_decisions(graph, query, index)
    handles = {item["guides"][0]: key for key, item in graph["retrieval_concepts"].items()
               if item.get("manual") and key not in excluded}
    sections = {(owner, s["id"]): s for owner in handles for s in graph["sections"][owner]
                if s["level"] > 1}
    searches = {}
    for goal, (quote, cue) in zip(goals, needs):
        if len(cue) > 240 or not features(cue) or separate_effects(cue)[1]:
            raise ValueError("Use a short description of the desired behavior")
        if goal["status"] != "check-exclusion" and not goal.get("ambiguous_span"):
            searches[goal["number"]] = (quote, cue)
    texts = list(dict.fromkeys(t for pair in searches.values() for t in pair))
    semantic = index.topics.semantic
    vectors = semantic.search(texts) if semantic is not None and texts else {}
    topics = {t: index.topics.search(t, vectors.get(t)) for t in texts}
    channels = {t: _channel(_rank(graph, t, task, index, explain=False,
                                  vectors=vectors.get(t))[0], sections) for t in texts}
    terms = {n: features(quote) | features(cue) for n, (quote, cue) in searches.items()}
    rows, weights = _passages(graph, lines, task, handles, set().union(*terms.values())) if terms else ([], {})
    results = []
    for goal in goals:
        number = goal["number"]
        item = {"number": number, "quote": goal["quote"], "choices": []}
        results.append(item)
        if number not in searches:
            item["status"] = "ambiguous-span" if goal.get("ambiguous_span") else "check-exclusion"
            continue
        quote, cue = searches[number]
        passages = _best_passages(rows, weights, terms[number])
        peak = max((v[0] for v in passages.values()), default=1)
        scores = {}
        for key in channels[quote].keys() | channels[cue].keys() | passages.keys():
            original = channels[quote].get(key, 0)
            paraphrase = channels[cue].get(key, 0)
            weight, words = passages[key][:2] if key in passages else (0, [])
            if not (original or paraphrase) and len(words) < 2:
                continue
            # Correlated phrasings should not count twice. A concentrated
            # sentence can rescue material outside the short topic labels.
            agreement = 0 if quote == cue else min(original, paraphrase)
            # Reward a chapter's own bilingual responsibility. A guide-wide
            # match is already in the channel and cannot identify a subsection.
            address = "#".join(key)
            direct = max(topics[t].get(address, (0,))[0] for t in (quote, cue))
            scores[key] = max(original, paraphrase) + .4 * agreement + max(weight / peak, direct / index.topics.MAX_SPARSE)
        item["choices"] = _choices(scores, passages, sections, handles, lines, graph)
        item["status"] = "compare" if item["choices"] else "unassigned"
    return {"needs": results, "unassigned_text": [u["text"] for u in unused],
            "excluded_effects": separate_effects(query)[1], "selection_required": True}
