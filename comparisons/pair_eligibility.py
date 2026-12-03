"""Separate pairwise availability from the registered three-model evaluation panel."""

import csv
import json
import sys
from collections import defaultdict
from datetime import timedelta

from forecast_vintages.audit import Releases, get_forecasts, wis
from forecast_vintages.design import DATES, MODELS, ROOT, STATES
from tools.analyze import classify


def measure():
    forecasts, _ = get_forecasts()
    releases = Releases.load()
    panels = defaultdict(list)
    for day in DATES:
        for loc in STATES:
            for horizon in range(4):
                end = str(day + timedelta(weeks=horizon))
                counts = [releases.lookup(loc, end, v) for v in ("first", "35d")]
                q = [forecasts.get((str(day), loc, horizon, model)) for model in MODELS]
                if (
                    any(status != "available" for _, _, status in counts)
                    or None in q[:2]
                ):
                    continue
                early, mature = (wis(q[1], y) - wis(q[0], y) for _, y, _ in counts)
                outcome = classify(early, mature)
                for panel in (
                    "pair_available",
                    "third_missing" if q[2] is None else "all_three",
                ):
                    panels[panel, horizon].append(outcome)
    archived = json.loads((ROOT / "results/summary.json").read_text())
    registered = [v for h in range(4) for v in panels["all_three", h]]
    if len(registered) != archived["primary_matched"] or any(
        registered.count(k) != v for k, v in archived["case_winner"].items()
    ):
        raise ValueError(
            "Three-model restriction differs from the registered comparison"
        )
    for h in range(4):
        for panel in ("all_three", "pair_available", "third_missing"):
            outcomes = panels[panel, h]
            baseline = outcomes.count("to_baseline")
            ensemble = outcomes.count("to_ensemble")
            rate = (
                f"{100 * (baseline + ensemble) / len(outcomes):.3f}" if outcomes else ""
            )
            yield (
                h,
                panel,
                len(outcomes),
                baseline,
                ensemble,
                outcomes.count("tie_in_either"),
                rate,
            )


if __name__ == "__main__":
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow(
        (
            "horizon_weeks",
            "eligibility",
            "cases",
            "to_baseline",
            "to_ensemble",
            "tie_in_either",
            "strict_reversal_pct",
        )
    )
    w.writerows(measure())
