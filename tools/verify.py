"""Independent weighted-interval and as-of checks against every archived score."""

import argparse
import csv
import gzip
import json
from collections import defaultdict
from datetime import date, timedelta
from math import isclose
from pathlib import Path

from forecast_vintages.audit import (
    PAIRS,
    VINTAGES,
    Releases,
    get_forecasts,
    interval_wis,
    wis,
)
from forecast_vintages.design import DATES, LEVELS, MODELS, ROOT, STATES


def check(out):
    summary = json.loads((out / "summary.json").read_text())
    q, err = get_forecasts()
    source = json.loads((ROOT / "data/sources.json").read_text())
    assert len(source["weekly_snapshots"]) == len(DATES) and len(source["files"]) == 73
    from tools.history import resolve

    assert resolve(ROOT / "data/first-parent.csv.gz") == source["weekly_snapshots"]
    for d, commit in source["weekly_snapshots"].items():
        assert len(commit["sha"]) == 40 and commit["commit_time"] <= d + "T23:59:59Z"
        for m in MODELS:
            assert "/" + commit["sha"] + "/" in source["files"][f"{d}-{m}.csv"]["url"]
    with gzip.open(ROOT / "data/vintages.csv.gz", "rt") as f:
        raw = defaultdict(lambda: defaultdict(set))
        for r in csv.DictReader(f):
            v = r["observation"]
            raw[r["location"], r["target_end_date"]][r["as_of"]].add(
                None if v in ("NA", "", "NaN") else int(float(v))
            )
    last = max(d for by in raw.values() for d in by)
    avail = {}
    revised = {}
    with gzip.open(out / "availability.csv.gz", "rt") as f:
        for x in csv.DictReader(f):
            issue = x["reference_date"]
            s = x["location"]
            h = int(x["horizon"])
            v = x["vintage"]
            k = (issue, s, h, v)
            assert k not in avail
            end = x["target_end_date"]
            assert str(date.fromisoformat(issue) + timedelta(weeks=h)) == end
            end_obs = raw[s, end]
            all_dates = sorted(end_obs)
            if v == "first":
                ds = [d for d in all_dates if any(i is not None for i in end_obs[d])][
                    :1
                ]
                censored = False
            else:
                age = int(v[:-1])
                cut = str(date.fromisoformat(end) + timedelta(days=age))
                ds = [d for d in all_dates if d <= cut][-1:]
                censored = cut > last
            expected = None
            if censored:
                reason = "right_censored"
                assert not x["as_of"]
            elif not ds:
                reason = "no_report"
            else:
                d = ds[0]
                assert x["as_of"] == d
                values = end_obs[d]
                expected = next(iter(values)) if len(values) == 1 else None
                reason = (
                    "ambiguous_release"
                    if len(values) > 1
                    else "missing_value"
                    if expected is None
                    else "available"
                )
            forecast_errors = [
                m + "/" + err.get((issue, s, h, m), "missing_forecast")
                for m in MODELS
                if (issue, s, h, m) not in q
            ]
            expected_status = (
                "|".join(forecast_errors + ([] if reason == "available" else [reason]))
                or "available"
            )
            assert x["status"] == expected_status
            assert x["observed"] == ("" if expected is None else str(expected))
            avail[k] = x["status"] == "available"
            if avail[k]:
                revised[k] = expected
    assert len(avail) == len(DATES) * len(STATES) * 4 * len(VINTAGES)
    count = 0
    seen = set()
    max_gap = 0
    with gzip.open(out / "scorecards.csv.gz", "rt") as f:
        for x in csv.DictReader(f):
            key = (x["reference_date"], x["location"], int(x["horizon"]), x["vintage"])
            pair = (*key, x["model"])
            assert avail[key] and pair not in seen
            seen.add(pair)
            values = q[(*key[:3], x["model"])]
            y = revised[key]
            independent = interval_wis(values, y)
            published = float(x["wis"])
            max_gap = max(max_gap, abs(independent - published))
            assert isclose(independent, published, abs_tol=6e-8, rel_tol=0)
            assert isclose(
                values[LEVELS.index(0.5)] - y,
                float(x["median_forecast_minus_observation"]),
                abs_tol=6e-8,
            )
            for (low, high), column in zip(
                PAIRS, ("covered_50", "covered_80", "covered_95"), strict=True
            ):
                assert (
                    values[LEVELS.index(low)] <= y <= values[LEVELS.index(high)]
                ) == bool(int(x[column]))
            count += 1
    assert count == sum(avail.values()) * len(MODELS)
    assert (
        sum(avail[k] and avail[(*k[:3], "35d")] for k in avail if k[-1] == "first")
        == summary["primary_matched"]
    )
    assert sum(summary["case_winner"].values()) == summary["primary_matched"]
    assert wis([1.0] * len(LEVELS), 4) == 3.0
    for y in (0, 1, 54, 85):
        values = tuple(range(23))
        assert isclose(wis(values, y), interval_wis(values, y), abs_tol=1e-12)
    trial = Releases(
        {
            ("01", "2025-11-01"): {
                "2025-11-05": {4},
                "2025-11-12": {5, 7},
                "2025-12-08": {15},
            }
        }
    )
    assert trial.lookup("01", "2025-11-01", "14d")[2] == "ambiguous_release"
    assert trial.lookup("01", "2025-11-01", "35d")[2] == "ambiguous_release"
    assert trial.lookup("01", "2025-11-01", "56d")[2] == "right_censored"
    print(
        f"Verified {len(avail):,} as-of decisions and {count:,} scorecards, including coverage, sums and duplicate handling. Largest independent WIS difference {max_gap:.2g}."
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, default=ROOT / "results")
    check(p.parse_args().out)
