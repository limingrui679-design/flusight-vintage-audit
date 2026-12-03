"""Read stored scorecards to distinguish individual reversals, group rankings and distinct target weeks."""

import argparse
import csv
import gzip
import json
import statistics
from collections import Counter, defaultdict
from datetime import date, timedelta
from itertools import combinations
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from forecast_vintages.design import MODELS, ROOT
from tools.analyze import classify


def report(out):
    with gzip.open(out / "scorecards.csv.gz", "rt") as f:
        by = defaultdict(dict)
        for r in csv.DictReader(f):
            if r["vintage"] in ("first", "35d"):
                by[r["reference_date"], r["location"], int(r["horizon"])][
                    r["vintage"], r["model"]
                ] = (float(r["wis"]), int(r["observed"]), r["as_of"])
    counts = defaultdict(Counter)
    distinct = {}
    flip = None
    for (ref, s, h), v in by.items():
        if len(v) != 2 * len(MODELS):
            continue
        first = v["first", MODELS[1]][0] - v["first", MODELS[0]][0]
        late = v["35d", MODELS[1]][0] - v["35d", MODELS[0]][0]
        outcome = classify(first, late)
        counts[h][outcome] += 1
        end = str(date.fromisoformat(ref) + timedelta(weeks=h))
        pair = (v["first", MODELS[0]][1], v["35d", MODELS[0]][1])
        if (s, end) in distinct:
            assert distinct[s, end] == pair
        distinct[s, end] = pair
        if outcome in ("to_baseline", "to_ensemble") and (
            flip is None or abs(late - first) > flip["score_shift"]
        ):
            flip = {
                "reference": ref,
                "location": s,
                "horizon": h,
                "ending": end,
                "counts": pair,
                "first_margin": first,
                "mature_margin": late,
                "winner_change": outcome,
                "score_shift": abs(late - first),
            }
    with (out / "state-horizon.csv").open() as f:
        groups = [
            r for r in csv.DictReader(f) if int(r["matched_reference_weeks"]) >= 8
        ]
    changes = []
    relative = {}
    for r in groups:
        for left, right in combinations(MODELS, 2):
            a = float(r["first_" + left]) - float(r["first_" + right])
            b = float(r["day35_" + left]) - float(r["day35_" + right])
            if classify(a, b) in ("to_baseline", "to_ensemble"):
                changes.append(
                    [
                        r["location"],
                        int(r["horizon"]),
                        left,
                        right,
                        round(a, 6),
                        round(b, 6),
                    ]
                )
    for name in MODELS:
        relative[name] = {}
        for label in ("first", "day35"):
            ratios = [
                float(r[label + "_" + name]) / float(r[label + "_" + MODELS[0]])
                for r in groups
                if float(r[label + "_" + MODELS[0]]) > 0
            ]
            relative[name][label] = statistics.mean(ratios)
    result = {
        "distinct_state_target_weeks": len(distinct),
        "distinct_revised": sum(a != b for a, b in distinct.values()),
        "case_flips_by_horizon": {str(k): dict(v) for k, v in counts.items()},
        "state_horizon_pair_reversals": changes,
        "largest_case_reversal": flip,
        "equally_weighted_state_horizon_wis_ratio": relative,
    }
    (out / "detail.json").write_text(
        json.dumps(result, indent=2, sort_keys=True) + "\n"
    )
    # Show how preliminary and mature evaluations can disagree at each forecast horizon.
    fig, ax = plt.subplots(figsize=(7.4, 4.1), layout="constrained")
    for offs, category, c, label in [
        (-0.17, "to_baseline", "#b04a2c", "New winner: baseline"),
        (0.17, "to_ensemble", "#176475", "New winner: ensemble"),
    ]:
        vals = [100 * counts[h][category] / sum(counts[h].values()) for h in range(4)]
        bars = ax.bar(
            [h + offs for h in range(4)], vals, width=0.32, label=label, color=c
        )
        ax.bar_label(bars, fmt="%.1f%%", padding=3, fontsize=9)
    ax.set(
        xticks=range(4),
        xlabel="Forecast horizon in weeks",
        ylabel="Share of matched cases (%)",
        title="Which forecast won after the count was revised?",
    )
    ax.set_ylim(0, ax.get_ylim()[1] * 1.25)
    ax.legend(frameon=False, ncol=2)
    ax.spines[["top", "right"]].set_visible(False)
    fig.savefig(out / "winner-changes.png", dpi=160)
    plt.close(fig)
    print(
        f"{len(distinct)} unique state/target weeks; {len(changes)} pairwise state-horizon rank changes across all three methods."
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, default=ROOT / "results")
    report(p.parse_args().out)
