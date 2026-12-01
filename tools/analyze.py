"""Score a balanced panel and quantify region-by-horizon ranking changes under reporting revisions."""

import argparse
import csv
import json
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path

import numpy as np

from forecast_vintages.audit import VINTAGES, Releases, get_forecasts, score
from forecast_vintages.design import DATES, MODELS, ROOT, STATES


def write_csv(path, header, rows):
    from tools.sources import write_gzip

    if path.suffix == ".gz":
        write_gzip(path, header, rows)
        return
    with path.open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def sign(x):
    return int(x > 1e-8) - int(x < -1e-8)


def classify(a, b):
    if not sign(a) or not sign(b):
        return "tie_in_either"
    if sign(a) == sign(b):
        return "same_winner"
    return "to_ensemble" if b < 0 else "to_baseline"


def main(out):
    out.mkdir(parents=True, exist_ok=True)
    predictions, errors = get_forecasts()
    obs = Releases.load()
    missing = Counter()
    original = 0
    audit = []
    records = []
    cases = {}
    bins = defaultdict(list)
    for issue in DATES:
        day = str(issue)
        for s in STATES:
            for h in range(4):
                original += 1
                end = str(issue + timedelta(weeks=h))
                qs = [predictions.get((day, s, h, m)) for m in MODELS]
                why = [
                    m + "/" + errors.get((day, s, h, m), "missing_forecast")
                    for m, q in zip(MODELS, qs, strict=True)
                    if q is None
                ]
                vint = {v: obs.lookup(s, end, v) for v in VINTAGES}
                for v, (stamp, y, status) in vint.items():
                    reasons = why + ([] if status == "available" else [status])
                    audit.append(
                        [
                            day,
                            s,
                            h,
                            end,
                            v,
                            stamp,
                            y,
                            "|".join(reasons) if reasons else "available",
                        ]
                    )
                    for reason in reasons:
                        missing[(v, reason)] += 1
                    if reasons:
                        continue
                    results = [score(q, y) for q in qs]
                    cases[(day, s, h, v)] = (y, stamp, results)
                    for m, (w, err, cov) in zip(MODELS, results, strict=True):
                        records.append(
                            [
                                day,
                                s,
                                h,
                                end,
                                v,
                                stamp,
                                y,
                                m,
                                round(w, 9),
                                round(err, 9),
                                *cov,
                            ]
                        )
    header = [
        "reference_date",
        "location",
        "horizon",
        "target_end_date",
        "vintage",
        "as_of",
        "observed",
    ]
    write_csv(out / "availability.csv.gz", header + ["status"], audit)
    write_csv(
        out / "scorecards.csv.gz",
        header
        + [
            "model",
            "wis",
            "median_forecast_minus_observation",
            "covered_50",
            "covered_80",
            "covered_95",
        ],
        records,
    )

    def matched(needed):
        return [
            k[:3]
            for k in cases
            if k[-1] == "first" and all((*k[:3], v) in cases for v in needed)
        ]

    primary = matched(("35d",))
    common = matched(VINTAGES)
    by_vintage = []
    group_ranks = []
    change = []
    delta = []
    age = []
    example = None
    for day, s, h in primary:
        yi, ai, early = cases[day, s, h, "first"]
        yl, al, late = cases[day, s, h, "35d"]
        e = early[1][0] - early[0][0]
        l = late[1][0] - late[0][0]
        key = (day, s, h)
        change.append((classify(e, l), yl - yi))
        delta.append(l - e)
        end = date.fromisoformat(day) + timedelta(weeks=h)
        age.append(
            ((date.fromisoformat(ai) - end).days, (date.fromisoformat(al) - end).days)
        )
        bins[(s, h)].append((early, late))
        if example is None or abs(l - e) > example[0]:
            example = (abs(l - e), key, yi, yl, ai, al, e, l)
    for (s, h), pairs in sorted(bins.items()):
        initial = np.mean([[x[0] for x in left] for left, right in pairs], axis=0)
        mature = np.mean([[x[0] for x in right] for left, right in pairs], axis=0)
        shift = classify(initial[1] - initial[0], mature[1] - mature[0])
        group_ranks.append(
            [
                s,
                h,
                len(pairs),
                *(round(v, 9) for v in initial),
                *(round(v, 9) for v in mature),
                shift,
            ]
        )
    write_csv(
        out / "state-horizon.csv",
        [
            "location",
            "horizon",
            "matched_reference_weeks",
            *["first_" + m for m in MODELS],
            *["day35_" + m for m in MODELS],
            "ensemble_vs_baseline",
        ],
        group_ranks,
    )
    for keys, label, versions in [
        (primary, "primary", ("first", "35d")),
        (common, "four_vintage", VINTAGES),
    ]:
        for v in versions:
            for i, m in enumerate(MODELS):
                scores = [cases[(*k, v)][2][i] for k in keys]
                by_vintage.append(
                    {
                        "panel": label,
                        "vintage": v,
                        "model": m,
                        "cases": len(scores),
                        "mean_wis": float(np.mean([a for a, _, _ in scores])),
                        "mean_signed_error": float(np.mean([b for _, b, _ in scores])),
                        "coverage": np.mean([c for _, _, c in scores], axis=0).tolist(),
                    }
                )
    # Circular four-week blocks keep each issue week's models, locations and horizons together.
    sums = defaultdict(list)
    for k, val in zip(primary, delta, strict=True):
        sums[k[0]].append(val)
    totals = np.array([sum(sums[str(d)]) for d in DATES])
    sizes = np.array([len(sums[str(d)]) for d in DATES])
    rng = np.random.default_rng(1738)

    def interval(block):
        starts = rng.integers(
            len(DATES), size=(5000, (len(DATES) + block - 1) // block)
        )
        idx = ((starts[:, :, None] + np.arange(block)) % len(DATES)).reshape(5000, -1)[
            :, : len(DATES)
        ]
        dist = totals[idx].sum(axis=1) / sizes[idx].sum(axis=1)
        return list(map(float, np.quantile(dist, [0.025, 0.975])))

    effects = Counter(x[0] for x in change)
    stats = {
        "planned_cases": original,
        "primary_matched": len(primary),
        "four_vintage_matched": len(common),
        "exclusions": [[v, reason, n] for (v, reason), n in sorted(missing.items())],
        "case_winner": dict(effects),
        "numeric_revisions": sum(y != 0 for _, y in change),
        "median_absolute_revision": float(np.median([abs(y) for _, y in change])),
        "largest_absolute_revision": max(abs(y) for _, y in change),
        "mean_paired_change_ensemble_minus_baseline": float(np.mean(delta)),
        "reference_week_block_intervals": {str(b): interval(b) for b in (2, 4, 8)},
        "state_horizon_at_least_8": dict(
            Counter(r[-1] for r in group_ranks if r[2] >= 8)
        ),
        "state_horizon_total": len(group_ranks),
        "publication_age_days_first_and_35": [
            [int(min(x)), float(np.median(x)), int(max(x))] for x in zip(*age)
        ],
        "example_largest_score_change": example,
        "scores": by_vintage,
    }
    (out / "summary.json").write_text(
        json.dumps(stats, indent=2, sort_keys=True, allow_nan=False) + "\n"
    )
    print(
        f"{len(primary)}/{original} matched forecast cases, {len(common)} four-vintage cases. Paired winner changes: {dict(effects)}"
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, default=ROOT / "results")
    main(p.parse_args().out)
