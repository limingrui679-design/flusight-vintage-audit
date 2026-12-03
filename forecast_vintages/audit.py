"""Point-in-time observations and equivalent quantile/interval forms of the weighted interval score."""

import csv
import gzip
from bisect import bisect_right
from collections import defaultdict
from datetime import date, timedelta
from itertools import pairwise
from math import isfinite

from .design import LEVELS, ROOT

VINTAGES = ("first", "14d", "35d", "56d")
PAIRS = ((0.25, 0.75), (0.10, 0.90), (0.025, 0.975))


def wis(values, observation):
    if (
        len(values) != len(LEVELS)
        or not all(isfinite(x) and x >= 0 for x in values)
        or any(b < a for a, b in pairwise(values))
    ):
        raise ValueError(
            "expected ordered nonnegative values on the complete hub quantile grid"
        )
    if not isfinite(observation) or observation < 0:
        raise ValueError("invalid count")
    return (
        2
        * sum(
            (p if observation >= v else p - 1) * (observation - v)
            for p, v in zip(LEVELS, values, strict=True)
        )
        / len(values)
    )


def interval_wis(values, y):
    k = len(values) // 2
    total = 0.5 * abs(y - values[k])
    for i, p in enumerate(LEVELS[:k]):
        l, u = values[i], values[-1 - i]
        total += p * (u - l) + max(0, l - y) + max(0, y - u)
    return total / (k + 0.5)


def score(values, y):
    lookup = dict(zip(LEVELS, values, strict=True))
    return (
        wis(values, y),
        lookup[0.5] - y,
        tuple(int(lookup[l] <= y <= lookup[u]) for l, u in PAIRS),
    )


def get_forecasts():
    raw = defaultdict(lambda: defaultdict(set))
    with gzip.open(ROOT / "data/forecasts.csv.gz", "rt") as f:
        for r in csv.DictReader(f):
            key = (r["reference_date"], r["location"], int(r["horizon"]), r["model"])
            try:
                v = float(r["value"])
            except ValueError:
                v = float("nan")
            raw[key][float(r["quantile"])].add(v)
    outputs = {}
    errors = {}
    for key, grid in raw.items():
        if set(grid) != set(LEVELS):
            errors[key] = "incomplete_quantiles"
            continue
        if any(len(s) != 1 for s in grid.values()):
            errors[key] = "conflicting_forecasts"
            continue
        q = tuple(next(iter(grid[p])) for p in LEVELS)
        if any(not isfinite(x) or x < 0 for x in q) or any(
            a > b for a, b in pairwise(q)
        ):
            errors[key] = "invalid_quantiles"
            continue
        outputs[key] = q
    return outputs, errors


class Releases:
    def __init__(self, raw):
        self.records = {key: sorted(entries.items()) for key, entries in raw.items()}
        self.latest = max(d for entries in self.records.values() for d, _ in entries)

    @classmethod
    def load(cls):
        raw = defaultdict(lambda: defaultdict(set))
        with gzip.open(ROOT / "data/vintages.csv.gz", "rt") as f:
            for r in csv.DictReader(f):
                value = r["observation"]
                y = None if value in ("", "NA", "NaN") else float(value)
                if y is not None and (not isfinite(y) or y < 0 or not y.is_integer()):
                    raise ValueError("invalid hospital count")
                raw[(r["location"], r["target_end_date"])][r["as_of"]].add(
                    None if y is None else int(y)
                )
        return cls(raw)

    def lookup(self, loc, end, vintage):
        history = self.records.get((loc, end), [])
        # The protocol starts with the first publication after the target week ends.
        stamps = [d for d, _ in history]
        eligible_from = bisect_right(stamps, end)
        if vintage == "first":
            entry = next(
                (
                    (d, v)
                    for d, v in history[eligible_from:]
                    if any(y is not None for y in v)
                ),
                None,
            )
        else:
            if vintage not in VINTAGES:
                raise ValueError(vintage)
            cutoff = (
                date.fromisoformat(end) + timedelta(days=int(vintage[:-1]))
            ).isoformat()
            if cutoff > self.latest:
                return None, None, "right_censored"
            pos = bisect_right(stamps, cutoff)
            entry = history[pos - 1] if pos > eligible_from else None
        if entry is None:
            return None, None, "no_report"
        d, values = entry
        if len(values) != 1:
            return d, None, "ambiguous_release"
        y = next(iter(values))
        return (d, None, "missing_value") if y is None else (d, y, "available")
