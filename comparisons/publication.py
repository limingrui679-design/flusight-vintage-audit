"""Time-respecting release policy for revisiting aggregate forecast rankings."""

import argparse
import csv
import gzip
import io
import json
import math
from collections import defaultdict
from datetime import date, timedelta

from forecast_vintages.audit import Releases, get_forecasts, wis
from forecast_vintages.design import DATES, MODELS, ROOT
from forecast_vintages.fragility import reversal_distances
from tools.analyze import sign


def settled_history(releases):
    history = []
    for state, target in releases.records:
        _, first, status = releases.lookup(state, target, "first")
        _, mature, final = releases.lookup(state, target, "35d")
        if status == final == "available":
            cutoff = (date.fromisoformat(target) + timedelta(days=35)).isoformat()
            history.append((cutoff, state, abs(mature - first)))
    return sorted(history)


def eligible(history, stamp, state):
    past = [(s, n) for cutoff, s, n in history if cutoff < stamp]
    local = [n for s, n in past if s == state]
    pooled = sorted(n for _, n in past)
    if not pooled:
        raise ValueError("no settled historical targets")
    return {"pooled": pooled, "state": sorted(local) if len(local) >= 6 else pooled}


def run():
    forecasts, _ = get_forecasts()
    releases = Releases.load()
    history = settled_history(releases)
    pairs = defaultdict(dict)
    with gzip.open(ROOT / "results/scorecards.csv.gz", "rt") as stream:
        for r in csv.DictReader(stream):
            if (
                r["model"] == MODELS[0]
                and r["vintage"] in ("first", "35d")
                and r["reference_date"] >= DATES[12].isoformat()
            ):
                key = r["reference_date"], r["location"], int(r["horizon"])
                pairs[key][r["vintage"]] = (r["as_of"], int(r["observed"]))
    rows = []
    for (issue, state, h), obs in sorted(pairs.items()):
        if "first" not in obs or "35d" not in obs:
            continue
        stamp, early = obs["first"]
        late = obs["35d"][1]
        b, e = (forecasts[issue, state, h, m] for m in MODELS[:2])
        early_sign = sign(wis(e, early) - wis(b, early))
        if not early_sign:
            continue
        flip = int(sign(wis(e, late) - wis(b, late)) == -early_sign)
        down, up = reversal_distances(e, b, early)
        threat = min((n for n in (down, up) if n is not None), default=math.inf)
        for method, scores in eligible(history, stamp, state).items():
            for q in (50, 75, 90):
                radius = scores[(q * len(scores) + 99) // 100 - 1]
                rows.append(
                    dict(
                        issue=issue,
                        state=state,
                        horizon=h,
                        first_as_of=stamp,
                        method=method,
                        percentile=q,
                        prior_targets=len(scores),
                        radius=radius,
                        nearest_crossing="" if threat == math.inf else threat,
                        flagged=int(threat <= radius),
                        reversal=flip,
                    )
                )
    return rows


def summarise(rows):
    groups = defaultdict(list)
    for r in rows:
        for h in ("all", str(r["horizon"])):
            groups[h, r["method"], r["percentile"]].append(r)
    output = []
    for (h, m, q), sample in sorted(groups.items()):
        flagged = sum(r["flagged"] for r in sample)
        reversals = sum(r["reversal"] for r in sample)
        captured = sum(r["reversal"] * r["flagged"] for r in sample)
        output.append(
            dict(
                horizon=h,
                method=m,
                percentile=q,
                cases=len(sample),
                flagged=flagged,
                reversals=reversals,
                captured=captured,
                published=len(sample) - flagged,
                missed=reversals - captured,
            )
        )
    return output


def table(rows):
    f = io.StringIO()
    w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return f.getvalue().encode()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    rows = run()
    summary = summarise(rows)
    for name, body in (
        ("comparisons/publication-cases.csv.gz", table(rows)),
        ("comparisons/publication-summary.csv", table(summary)),
        (
            "showcase/publication.json",
            (json.dumps(summary, separators=(",", ":")) + "\n").encode(),
        ),
    ):
        file = ROOT / name
        archive = file.suffix == ".gz"
        if args.write:
            file.write_bytes(gzip.compress(body, mtime=0) if archive else body)
        elif (
            gzip.decompress(file.read_bytes()) if archive else file.read_bytes()
        ) != body:
            raise ValueError(f"Replayed output differs in {name}")
    print(f"Verified {len(rows)} chronological decisions across six review rules.")


if __name__ == "__main__":
    main()
