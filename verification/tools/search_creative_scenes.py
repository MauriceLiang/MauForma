#!/usr/bin/env python3
"""Rank original runnable references by interaction, structure and available media."""
import argparse
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
CATALOG = ROOT / "resources/data/creative-scene-catalog.json"
def search(query="", interaction="", shape="", mode="", media=(), max_cost="high", limit=5):
    costs = {"low": 0, "medium": 1, "high": 2}
    rows = json.loads(CATALOG.read_text("utf-8"))["cases"]
    tokens = query.casefold().split()
    result = []
    for row in rows:
        if costs[row["cost"]] > costs[max_cost] or (mode and row["mode"] != mode):
            continue
        if media and not set(media).intersection(row["media"]):
            continue
        reasons = []
        score = 0
        for key, val, weight in (("interaction", interaction, 12), ("shape", shape, 9)):
            if val and val.casefold() in row[key].casefold():
                score += weight
                reasons.append(key + ": " + row[key])
        for term in tokens:
            if any(term in t.casefold() for t in row["tags"] + [row["id"],row["desc"],row["interaction"],row["shape"]]):
                score += 3
                reasons.append("query: " + term)
        if media:
            score += 2
            reasons.append("available media: " + ", ".join(sorted(set(media).intersection(row["media"]))))
        if (tokens or interaction or shape) and not any(x.startswith(("interaction:","shape:","query:")) for x in reasons):
            continue
        result.append(dict(row, score=score, reasons=reasons, evidence="synthetic reference, independent design quality unverified"))
    return sorted(result, key=lambda x:(-x["score"],costs[x["cost"]],x["id"]))[:limit]
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--query",default="")
    p.add_argument("--interaction",default="")
    p.add_argument("--shape",default="")
    p.add_argument("--mode",choices=["Persuade","Experience","Operate","Read"],default="")
    p.add_argument("--media",action="append",default=[])
    p.add_argument("--max-cost",choices=["low","medium","high"],default="high")
    p.add_argument("--limit",type=int,default=5,choices=range(1,10))
    a=p.parse_args()
    print(json.dumps(search(a.query,a.interaction,a.shape,a.mode,a.media,a.max_cost,a.limit),ensure_ascii=False,indent=2))
if __name__=="__main__":main()
