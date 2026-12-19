"""Retrieve guide responsibilities independently of chapter language or length."""
from collections import Counter, defaultdict
from math import log
import re

from graph import normalized
from relevance import stem

WORDS = re.compile(r"[a-z0-9]+|[\u3400-\u9fff]+")
STOP = set("the a an and or but with for too only is are am on in of it that this as from at to "
           "by my we i want need should could would can how do does please help you your when "
           "which who have has had into so using use all there what me make will be get our just "
           "if up down its still then was were about after before while not without also "
           "someone anyone them they their him her some any another again same between "
           "through where more during both each every now other instead there than two "
           "here across just thing next often such why these those".split())


def features(text):
    """Count a word or continuous Han span once, including inflected forms."""
    result = set()
    for part in WORDS.findall(normalized(text)):
        if part.isascii():
            if len(part) >= 2 and part not in STOP:
                result.add(stem(part))
        else:
            for n in range(2, min(len(part), 4) + 1):
                result.update(part[i:i+n] for i in range(len(part)-n+1))
    return result


def topic_rows(graph):
    for key, pairs in sorted(graph.get("guide_topics", {}).items()):
        for en, zh, *section in pairs:
            yield key + ("#" + section[0] if section else ""), en, zh


class TopicIndex:
    MAX_SPARSE = 29

    def __init__(self, graph, semantic=None):
        self.semantic = semantic
        self.anchors = defaultdict(set)
        self.phrase_lengths = set()
        for owner, chapters in graph.get("chapter_vocabulary", {}).items():
            for sid, words in chapters.items():
                for term in normalized(words).split():
                    if "_" in term:
                        phrase = term.split("_")
                        self.phrase_lengths.add(len(phrase))
                        self.anchors[" ".join(map(stem, phrase))].add((owner, sid))
                    elif term not in STOP and len(term) > 1:
                        self.anchors[stem(term) if term.isascii() else term].add((owner, sid))
        self.postings = defaultdict(list)
        vocabulary = defaultdict(set)
        self.keys = []
        self.titles = {}
        for number, (key, en, zh) in enumerate(topic_rows(graph)):
            self.keys.append(key)
            terms = features(en) | features(zh)
            vocabulary[key.partition("#")[0]].update(terms)
            for term in terms:
                self.postings[term].append(number)
        # A new chapter in the same guide does not create another independent
        # owner of its vocabulary. Estimate rarity across guides, not headings.
        df = Counter(term for words in vocabulary.values() for term in words)
        self.idf = {term: log((len(vocabulary) + 1) / count) for term, count in df.items()}
        for key, sections in graph['sections'].items():
            for section in sections:
                self.titles[key, section['id']] = features(section['title'])

    def grounded(self, query):
        """Only complete cue words count. Share repeated cues across owners."""
        matches = defaultdict(dict)
        terms = features(query) & self.anchors.keys()
        # Phrasal verbs and quantifiers lose their meaning if stopwords are
        # removed. Keep contiguous tokens, without crossing a clause boundary.
        for span in re.findall(r"[a-z0-9]+(?:[ -]+[a-z0-9]+)+", normalized(query)):
            words = list(map(stem, WORDS.findall(span)))
            for size in self.phrase_lengths:
                for i in range(len(words) - size + 1):
                    phrase = " ".join(words[i:i + size])
                    if phrase in self.anchors:
                        terms.add(phrase)
        terms.difference_update({part for t in terms if " " in t for part in t.split()})
        for word in sorted(terms):
            if not word.isascii() and any(word != v and word in v for v in terms):
                continue
            targets = self.anchors[word]
            specificity = 1.5 if " " in word or (not word.isascii() and len(word) > 2) else 1
            rarity = specificity / len({owner for owner, _ in targets}) ** .5
            for target in targets:
                matches[target][word] = rarity
        return matches

    def search(self, query, vectors=None):
        found = defaultdict(list)
        for term in features(query):
            for number in self.postings.get(term, ()):
                found[number].append(term)
        scores = {}
        for number, terms in found.items():
            # A four-character expression must not also vote for every subword.
            distinct = sorted(t for t in terms if t.isascii() or not any(t != v and t in v for v in terms))
            weight = sum(self.idf[t] for t in distinct)
            key = self.keys[number]
            if weight > scores.get(key, (0,))[0]:
                scores[key] = weight, distinct
        results = {}
        for key in sorted(scores.keys() | (vectors or {}).keys()):
            weight, matched = scores.get(key, (0, []))
            sparse = min(self.MAX_SPARSE, weight * 3)
            dense = (vectors or {}).get(key, 0)
            # Correlated channels are evidence of the same responsibility.
            bonus = max(sparse, dense) + .35 * min(sparse, dense)
            if bonus >= 5:
                results[key] = (round(bonus, 3), matched, round(dense, 3))
        return results
