"""Rank a fixed daily budget of provisional WIS results using prior signed revisions."""

import argparse
import csv
import gzip
import io
import json
import math
from collections import Counter, defaultdict
from datetime import date, timedelta

from forecast_vintages.audit import Releases, get_forecasts, wis
from forecast_vintages.design import ROOT, MODELS
from forecast_vintages.fragility import reversal_distances
from tools.analyze import sign

RULES = ("Smallest crossing", "Pooled revisions", "State revisions")


def settled(releases):
    history = []
    for state, target in releases.records:
        _, early, status = releases.lookup(state, target, "first")
        _, late, final = releases.lookup(state, target, "35d")
        if status == final == "available":
            history.append(
                (
                    (date.fromisoformat(target) + timedelta(days=35)).isoformat(),
                    state,
                    late - early,
                )
            )
    return history


def compute():
    releases = Releases.load()
    forecasts, _ = get_forecasts()
    history = settled(releases)
    decisions = []
    with gzip.open(ROOT / "comparisons/publication-cases.csv.gz", "rt") as f:
        for r in csv.DictReader(f):
            if r["method"] == "state" and r["percentile"] == "75":
                decisions.append(r)
    batches = defaultdict(list)
    for r in decisions:
        batches[r["first_as_of"]].append(r)
    ledger = []
    summary = defaultdict(lambda: dict(slots=0, caught=0, random=0.0, batches=0))
    for stamp, batch in sorted(batches.items()):
        prior = defaultdict(Counter)
        pool = Counter()
        for cutoff, state, value in history:
            if cutoff < stamp:
                pool[value] += 1
                prior[state][value] += 1
        if not pool:
            raise ValueError("No settled reports before this batch")
        examples = []
        for row in batch:
            state, issue, h = row["state"], row["issue"], int(row["horizon"])
            target = (date.fromisoformat(issue) + timedelta(weeks=h)).isoformat()
            known, early, status = releases.lookup(state, target, "first")
            assert known == stamp and status == "available"
            b, e = (forecasts[issue, state, h, m] for m in MODELS[:2])
            direction = sign(wis(e, early) - wis(b, early))
            assert direction
            dn, up = reversal_distances(e, b, early)
            crossing = min((v for v in (dn, up) if v is not None), default=math.inf)
            flip = {
                d: sign(wis(e, max(0, early + d)) - wis(b, max(0, early + d)))
                == -direction
                for d in pool
            }
            local = prior[state] if prior[state].total() >= 6 else pool

            def rate(counts, flip=flip):
                return sum(m for d, m in counts.items() if flip[d]) / counts.total()

            z = dict(
                stamp=stamp,
                issue=issue,
                state=state,
                horizon=h,
                case_id=f"{issue}/{state}/{h}",
                first=early,
                observed_reversal=int(row["reversal"]),
                local_prior=local.total(),
                crossing=None if not math.isfinite(crossing) else crossing,
                pooled_score=rate(pool),
                state_score=rate(local),
            )
            examples.append(z)
        total_flips = sum(r["observed_reversal"] for r in examples)
        for method, field in zip(RULES, ["crossing", "pooled_score", "state_score"]):

            def order(r, field=field):
                if field == "crossing":
                    return math.inf if r[field] is None else r[field]
                return -r[field]

            order_list = sorted(examples, key=lambda r: (order(r), r["case_id"]))
            for index, case in enumerate(order_list, 1):
                case[
                    ("distance_rank", "pooled_rank", "state_rank")[RULES.index(method)]
                ] = index
            for capacity in (10, 25, 40):
                slots = len(examples) * capacity // 100
                picks = order_list[:slots]
                entry = summary[method, capacity]
                entry["slots"] += slots
                entry["caught"] += sum(r["observed_reversal"] for r in picks)
                entry["random"] += slots * total_flips / len(examples)
                entry["batches"] += 1
        ledger.extend(examples)
    totals = sum(r["observed_reversal"] for r in ledger)
    rows = [
        dict(
            rule=m,
            budget=b,
            **v,
            missed=totals - v["caught"],
            capture=round(100 * v["caught"] / totals, 3),
        )
        for (m, b), v in sorted(summary.items())
    ]
    for r in rows:
        r["random"] = round(r["random"], 3)
    return rows, sorted(ledger, key=lambda r: (r["stamp"], r["case_id"]))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    check = p.parse_args().check
    rows, ledger = compute()
    for r in ledger:
        for k in ("state_score", "pooled_score"):
            r[k] = round(r[k], 8)
    csv_out = io.StringIO()
    w = csv.DictWriter(csv_out, list(ledger[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(ledger)
    blobs = {
        "showcase/queue-capacity.json": (
            json.dumps({"rows": rows}, indent=2) + "\n"
        ).encode(),
        "comparisons/queue-cases.csv.gz": csv_out.getvalue().encode(),
    }
    for name, data in blobs.items():
        path = ROOT / name
        z = name.endswith(".gz")
        if check:
            if (gzip.decompress(path.read_bytes()) if z else path.read_bytes()) != data:
                raise SystemExit("Rebuild mismatch " + name)
        else:
            path.write_bytes(gzip.compress(data, mtime=0) if z else data)
