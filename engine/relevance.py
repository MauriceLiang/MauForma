"""Bilingual design vocabulary and evidence-weighted coverage. No model or service."""
from collections import defaultdict
import re
from graph import normalized

# Keep punctuation on the original request. Normalize only the matching surface.
WORD = re.compile(r"[a-z0-9]+")
HAN = re.compile(r"[\u3400-\u9fff]")
BOUNDARY = re.compile(
    r"(?:[;；。！？!?\n]+|(?<!\d)\.(?=\s|$)|[，,]\s*(?=(?:and|but|also|yet|while)\b|[\u3400-\u9fff]))"
    r"|(?=\b(?:but|while|then|also|whereas|yet|without adding|without using)\b|同时|还要|并且|另外|而且|还需|但是|不过|然后|不要加|不要用)"
    r"|(?=\band\s+(?:keep|let|make|show|restore|support|add|remove|allow|hide|preserve|avoid|ensure|fix|prevent|do not)\b)",
    re.I,
)


EXCLUDE = re.compile(
    r"^(?:(?:and|but|please|also|then)\s+|但|且|并|也|请|同时)*"
    r"(?:(?:do not|don['’]t|never)\s+(?:add|introduce|use|enable|install|include)\b"
    r"|without(?: adding| using)?\b|no\b|avoid\b"
    r"|(?:不要|别|不必|不想|不需要|禁止|不用|不要再|不允许)(?:添加|再加|加|用|引入|开启|做|使用|新增)?|拒绝)",
    re.I,
)
OPTIONAL_EFFECT = re.compile(
    r"\b(?:motion|animations?|transitions?|parallax|3d|webgl|shaders?|effects?|blur|glass|refraction)\b"
    r"|动效|动画|转场|视差|三维|着色器|特效|毛玻璃|玻璃|折射", re.I)
PRESERVE = re.compile(
    r"\b(?:remov\w*|los\w*|break\w*|disabl\w*|reduced|skip|change|alter|stop|turn off|take away)\b"
    r"|去掉|删|移除|丢|破坏|取消|关闭|关掉|禁用|修改|减少|停掉|影响|改变|打断|牺牲|损失", re.I)
# A symptom ("no transition plays") or an object of a preposition
# ("don't add steps to the transition") is not an opt-out.
INDIRECT = re.compile(r"\b(?:to|of|for|during|in|on|from|with)\b|给|为了|为现有|影响|把|side\s*$", re.I)
SYMPTOM = re.compile(r"^\s*(?:plays?|runs?|appears?|works?|happens?|starts?|shows?|is|was|when|after|before|on|if)\b", re.I)


EXCLUSION_BOUNDARY = re.compile(
    BOUNDARY.pattern + r"|[,，]|(?=\b(?:without|and do not|and don['’]t|instead)\b|但|不要|不需要|只需|只要|改为)", re.I)


def separate_effects(query):
    """Mask refusals in place, without changing a repeated phrase in another clause."""
    positive, guards = [], []
    start = 0
    for end in [m.start() for m in EXCLUSION_BOUNDARY.finditer(query)] + [len(query)]:
        part = query[start:end]
        start = end
        text = part.strip(" ,，。；;.!?！？\n")
        refusal = EXCLUDE.match(text)
        effect = OPTIONAL_EFFECT.search(text) if refusal else None
        if (effect and not PRESERVE.search(text)
                and not INDIRECT.search(text[refusal.end():effect.start()])
                and not (re.match(r"no\b", text, re.I) and SYMPTOM.search(text[effect.end():]))):
            guards.append(text)
            positive.append(" ; ")
        else:
            positive.append(part)
    return "".join(positive), guards


def clauses(query):
    """Retain short requirements, negations and the order of original text."""
    parts = [p.strip(" ，,。；;.!?！？\n") for p in BOUNDARY.split(query)]
    parts = [part for part in parts if part and (HAN.search(part) or WORD.search(part.casefold()))
             and not re.fullmatch(r"and|but|also|while|then|yet|同时|并且|但是|另外|然后", part, re.I)]
    return parts if len(parts) > 1 else []


def stem(word):
    """Conservative English inflections, used symmetrically on both sides."""
    if len(word) < 4:
        return word
    if word.endswith("ies"):
        word = word[:-3] + "y"
    elif word.endswith("s") and not word.endswith(("ss", "us", "is")):
        word = word[:-1]
    for suffix in ("ing", "ed"):
        if word.endswith(suffix) and len(word) >= len(suffix) + 3:
            word = word[:-len(suffix)]
            if word[-1:] == word[-2:-1] and word[-1] in "ptgn":
                word = word[:-1]
            break
    return word[:-1] if len(word) >= 4 and word.endswith("e") else word


def english(text):
    return tuple(map(stem, WORD.findall(text)))


class FacetIndex:
    """Only direct responsibilities can activate a profile. Context strengthens an existing match."""
    def __init__(self, graph):
        data = graph.get("search_facets", {})
        self.profiles = {guide: (set(profile["primary"]), set(profile["context"]))
                         for guide, profile in data.get("profiles", {}).items()}
        self.requires_context = {guide for guide, profile in data.get("profiles", {}).items()
                                 if profile.get("requires_context")}
        self.english = defaultdict(list)
        self.han = defaultdict(list)
        self.headings = defaultdict(set)
        for name, terms in data.get("vocabulary", {}).items():
            for term in terms:
                phrase = normalized(term)
                if HAN.search(phrase):
                    self.han[phrase[0]].append((phrase, name))
                else:
                    words = english(phrase)
                    if words:
                        self.english[words[0]].append((words, tuple(WORD.findall(phrase)), name))
                        self.headings[name].update(w for w in words if len(w) > 2)
        self.section_terms = {(key, s["id"]): set(english(normalized(s["title"])))
                              for key in self.profiles for s in graph["sections"][key]}

    def extract(self, query):
        matches = defaultdict(set)
        # Longest local match wins. Retain genuinely ambiguous labels, but do
        # not count their nested substrings as additional supporting evidence.
        end = 0
        for offset, char in enumerate(query):
            if offset < end:
                continue
            candidates = [(term, name) for term, name in self.han.get(char, ())
                          if query.startswith(term, offset)]
            if candidates:
                width = max(len(term) for term, _ in candidates)
                end = offset + width
                for term, name in candidates:
                    if len(term) == width:
                        matches[name].add(term)
        # An exact vocabulary entry beats a stem. Inflect a base form forwards
        # only, so "timing" cannot make every mention of "time" an animation.
        for chunk in re.findall(r"[a-z0-9]+(?:[ \t\-]+[a-z0-9]+)*", query):
            source = tuple(WORD.findall(chunk))
            words = tuple(map(stem, source))
            end = 0
            for offset, word in enumerate(words):
                if offset < end:
                    continue
                candidates = []
                for seq, base, name in self.english.get(word, ()):
                    actual = source[offset:offset + len(seq)]
                    if words[offset:offset + len(seq)] != seq:
                        continue
                    if any(a != b and (len(a) < len(b) or b.endswith(("ing", "ed")))
                           for a, b in zip(actual, base)):
                        continue
                    candidates.append(((len(seq), actual == base), name))
                if candidates:
                    best = max(key for key, _ in candidates)
                    end = offset + best[0]
                    for key, name in candidates:
                        if key == best:
                            matches[name].add(" ".join(source[offset:end]))
        return matches

    def evidence(self, query):
        matches = self.extract(query)
        evidence = {}
        for guide, (main, context) in self.profiles.items():
            direct = main.intersection(matches)
            if not direct:
                continue
            primary = set().union(*(matches[k] for k in direct))
            # Do not count a single ambiguous cue as its own supporting context.
            supporting = {k for k in context.intersection(matches) if matches[k] - primary}
            if guide in self.requires_context and not supporting:
                continue
            distinct = {english(term) if term.isascii() else term for term in primary}
            breadth = min(3, len(distinct)-1)
            strength = 12 + 8 * min(2, len(direct)-1) + 5 * breadth + 6 * min(3, len(supporting))
            evidence[guide] = (strength, direct, supporting)
        return matches, evidence

    def heading_bonus(self, guide, section, direct, supporting):
        words = self.section_terms[guide, section["id"]]
        return min(8, sum(3 for k in direct if words & self.headings[k])
                   + sum(2 for k in supporting if words & self.headings[k]))


def cover(candidates, relevance, features, count, diagnostics=None, *, preferred=()):
    """Diminishing returns for covering the same intent twice, with stable tie breaks."""
    selected = []
    remaining = list(candidates)
    covered = defaultdict(float)
    while remaining and len(selected) < count:
        def gain(key):
            return relevance[key] + sum(max(0, weight - covered[aspect])
                                        for aspect, weight in features.get(key, {}).items())
        # Resolve explicit decisions in order. Their evidence counts toward
        # coverage so that any remaining seats still add new information.
        best = next((key for key in preferred if key in remaining), None)
        if best is None:
            best = max(remaining, key=gain)
        if diagnostics is not None:
            diagnostics[best] = {"relevance": round(relevance[best], 3),
                                 "added_coverage": round(gain(best) - relevance[best], 3),
                                 "selection_score": round(gain(best), 3)}
        selected.append(best)
        remaining.remove(best)
        for aspect, weight in features.get(best, {}).items():
            covered[aspect] = max(covered[aspect], weight)
    return selected


def rerank(candidates, relevance, features, count, diagnostics=None, *, preferred=()):
    """Choose a small reading set jointly, then order it by marginal benefit.

    Two broad choices can overlap each other and crowd out a distinct need.
    An optimistic bound on independent gain keeps the search local. Supplied
    decisions keep their priority. Use the greedy order to break equal scores.
    """
    from itertools import combinations

    initial = cover(candidates, relevance, features, count, preferred=preferred)
    fixed = [key for key in initial if key in preferred]
    slots = len(initial) - len(fixed)
    if slots < 2 or len(initial) == len(candidates):
        return cover(initial, relevance, features, count, diagnostics, preferred=preferred)

    def value(keys):
        maxima = {}
        for key in keys:
            for signal, weight in features.get(key, {}).items():
                maxima[signal] = max(maxima.get(signal, 0), weight)
        return sum(relevance[key] for key in keys) + sum(maxima.values())

    best, score = initial, value(initial)
    base = value(fixed)
    potential = {key: value(fixed + [key]) - base for key in candidates if key not in fixed}
    # Inspect at most 220 triples even for a very broad query.
    pool = sorted(potential, key=potential.get, reverse=True)[:12]
    for subset in combinations(pool, slots):
        if base + sum(potential[key] for key in subset) <= score:
            continue
        proposal = fixed + list(subset)
        total = value(proposal)
        if total > score + 1e-8:
            best, score = proposal, total
    return cover(best, relevance, features, count, diagnostics, preferred=preferred)
