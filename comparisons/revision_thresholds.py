"""Compare first-release fragility with actual first-to-day-35 winner changes."""

import csv
import gzip
import sys
from collections import defaultdict

from forecast_vintages.audit import get_forecasts, wis
from forecast_vintages.design import ROOT, MODELS
from forecast_vintages.fragility import reversal_distances
from tools.analyze import sign


def main():
    forecasts, _ = get_forecasts()
    observations = defaultdict(dict)
    with gzip.open(ROOT / "results/scorecards.csv.gz", "rt") as stream:
        for row in csv.DictReader(stream):
            if row["model"] == MODELS[0] and row["vintage"] in ("first", "35d"):
                key = row["reference_date"], row["location"], int(row["horizon"])
                observations[key][row["vintage"]] = int(row["observed"])
    summary = defaultdict(lambda: [0] * 6)
    for key, releases in observations.items():
        if len(releases) != 2:
            continue
        counts = summary[key[-1]]
        early, mature = releases["first"], releases["35d"]
        base, ensemble = (forecasts[(*key, model)] for model in MODELS[:2])
        first = sign(wis(ensemble, early) - wis(base, early))
        last = sign(wis(ensemble, mature) - wis(base, mature))
        counts[0] += 1
        if not first:
            counts[1] += 1
            continue
        down, up = reversal_distances(ensemble, base, early)
        distances = [d for d in (down, up) if d is not None]
        for i, limit in enumerate((1, 5), start=2):
            counts[i] += bool(distances and min(distances) <= limit)
        counts[4] += not distances
        if last == -first:
            threshold = up if mature > early else down
            if threshold is None or threshold > abs(mature - early):
                raise ValueError(f"observed reversal failed its threshold at {key}")
            counts[5] += 1
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(
        (
            "horizon_weeks",
            "matched_pairs",
            "first_ties",
            "reversible_within_1",
            "reversible_within_5",
            "no_nonnegative_reversal",
            "actual_day35_strict_reversals",
        )
    )
    out.writerows((h, *v) for h, v in sorted(summary.items()))


if __name__ == "__main__":
    main()
