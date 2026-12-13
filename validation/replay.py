"""Re-evaluate editorial review when one check can resolve several rankings."""

import csv
import gzip
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
METHODS = [
    "Nearest crossing",
    "Largest single",
    "Sum pooled",
    "Sum state",
    "Perfect hindsight",
]


def load_cases():
    batches = defaultdict(lambda: defaultdict(list))
    seen = set()
    with gzip.open(HERE.parent / "comparisons/queue-cases.csv.gz", "rt") as f:
        for r in csv.DictReader(f):
            assert r["case_id"] not in seen
            seen.add(r["case_id"])
            target = (
                date.fromisoformat(r["issue"]) + timedelta(weeks=int(r["horizon"]))
            ).isoformat()
            batches[r["stamp"]][(r["state"], target)].append(r)
    assert sum(map(len, batches.values())) == len(
        {k for day in batches.values() for k in day}
    )
    assert len(seen) == 2448
    return batches


def aggregate(group):
    assert len({r["first"] for r in group}) == 1
    assert len({r["horizon"] for r in group}) == len(group)
    # Integer sums preserve ties on the archived eight-decimal release scores.
    state = [round(float(r["state_score"]) * 10**8) for r in group]
    return [
        -min(float(r["crossing"] or "inf") for r in group),
        max(state),
        sum(round(float(r["pooled_score"]) * 10**8) for r in group),
        sum(state),
        sum(int(r["observed_reversal"]) for r in group),
    ]


def score(batches, budget, omitted=""):
    samples = []
    for stamp, day in sorted(batches.items()):
        groups = {k: v for k, v in day.items() if k[0] != omitted}
        cap = len(groups) * budget // 100
        if not cap:
            continue
        scores = {k: aggregate(v) for k, v in groups.items()}
        hits = []
        distinct = []
        ranges = []
        neutral = []
        for j in range(len(METHODS)):
            order = sorted(groups, key=lambda k: (-scores[k][j], k))
            active = order[:cap]
            hits.append(sum(scores[k][-1] for k in active))
            distinct.append(sum(scores[k][-1] > 0 for k in active))
            # Exact ex-post bounds from every possible ordering of the cutoff tie.
            edge = scores[active[-1]][j]
            sure = [scores[k][-1] for k in order if scores[k][j] > edge]
            tie = sorted(scores[k][-1] for k in order if scores[k][j] == edge)
            left = cap - len(sure)
            neutral.append(sum(sure) + left * mean(tie))
            ranges.append([sum(sure) + sum(tie[:left]), sum(sure) + sum(tie[-left:])])
        assert max(hits) == hits[-1] and all(
            a <= v <= b for v, (a, b) in zip(hits, ranges, strict=True)
        )
        samples.append(
            {
                "date": stamp,
                "n": len(groups),
                "slots": cap,
                "caught": hits,
                "records": distinct,
                "bounds": ranges,
                "tie_mean": neutral,
                "random": cap * mean(s[-1] for s in scores.values()),
            }
        )
    return {
        "pct": budget,
        "slots": sum(s["slots"] for s in samples),
        "random": round(sum(s["random"] for s in samples), 4),
        "caught": [sum(x) for x in zip(*(s["caught"] for s in samples), strict=True)],
        "records": [sum(x) for x in zip(*(s["records"] for s in samples), strict=True)],
        "bounds": [
            [sum(s["bounds"][j][i] for s in samples) for i in range(2)]
            for j in range(len(METHODS))
        ],
        "tie_mean": [
            round(sum(s["tie_mean"][j] for s in samples), 4)
            for j in range(len(METHODS))
        ],
        "batches": samples,
    }


def compute():
    b = load_cases()
    all_groups = [x for day in b.values() for x in day.values()]
    states = sorted({k[0] for day in b.values() for k in day})
    scores = [score(b, p) for p in [10, 20, 25, 33, 50]]
    for item in scores:
        deltas = []
        for st in states:
            x = score(b, item["pct"], st)["caught"]
            deltas.append(x[3] - x[1])
        item["omit_state_vs_max"] = [min(deltas), max(deltas)]
    total = sum(aggregate(g)[-1] for g in all_groups)
    assert total == 192
    return {
        "methods": METHODS,
        "rows": scores,
        "states": len(states),
        "groups": len(all_groups),
        "batches": len(b),
        "flips": total,
        "affected": sum(aggregate(g)[-1] > 0 for g in all_groups),
    }


if __name__ == "__main__":
    import argparse
    import json

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check", action="store_true", help="Compare with the committed result"
    )
    args = parser.parse_args()
    out = HERE / "results.json"
    result = json.dumps(compute(), indent=2, allow_nan=False, sort_keys=True) + "\n"
    if args.check:
        if out.read_text() != result:
            raise SystemExit("Results differ from the committed replay")
        print("Reproduced", out.name)
    else:
        out.write_text(result)
