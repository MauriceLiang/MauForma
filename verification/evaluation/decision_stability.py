"""Compare independent Focus choices without reading any expected answers."""
import argparse
from collections import Counter
from itertools import combinations
import json
from pathlib import Path
from statistics import mean


def compare(runs):
    if len(runs) < 2 or not all(isinstance(run, dict) and run for run in runs):
        raise ValueError("Provide at least two nonempty decision maps")
    if any(run.keys() != runs[0].keys() for run in runs):
        raise ValueError("Decision maps must cover the same queries")
    consensus = {}
    first = identical = 0
    overlap = []
    for query in sorted(runs[0]):
        choices = [run[query] for run in runs]
        if any(not isinstance(keys, list) or len(keys) > 3
               or not all(isinstance(k, str) and k.strip() for k in keys)
               or len(set(keys)) != len(keys) for keys in choices):
            raise ValueError("Expected at most three distinct decision keys")
        first += all(keys and keys[0] == choices[0][0] for keys in choices)
        identical += all(set(keys) == set(choices[0]) for keys in choices)
        for left, right in combinations(map(set, choices), 2):
            if left or right:
                overlap.append(len(left & right) / len(left | right))
        votes = Counter(key for keys in choices for key in keys)
        points = Counter()
        for keys in choices:
            for position, key in enumerate(keys):
                points[key] += 3 - position
        # Require a strict majority. Focus fills any remaining places itself.
        supported = [key for key in votes if votes[key] * 2 > len(runs)]
        consensus[query] = sorted(supported, key=lambda k: (-votes[k], -points[k], k))[:3]
    return {"runs": len(runs), "queries": len(consensus), "same_first": first,
            "same_set": identical, "pairwise_jaccard": round(mean(overlap), 4) if overlap else None}, consensus


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("runs", nargs="+", type=Path)
    parser.add_argument("--consensus", type=Path, help="save majority choices for separate replay")
    args = parser.parse_args()
    try:
        stats, choices = compare([json.loads(path.read_bytes()) for path in args.runs])
        if args.consensus:
            with args.consensus.open("x", encoding="utf-8") as f:
                json.dump(choices, f, ensure_ascii=False, indent=2)
        print(json.dumps(stats, indent=2))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
