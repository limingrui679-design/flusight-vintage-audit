"""Transport a fixed editorial review queue. No tuning on the older seasons."""

import gzip
import hashlib
import json
from collections import Counter, defaultdict
from datetime import timedelta
from pathlib import Path

from prepare import HERE, configure, history

from comparisons.capacity import settled
from forecast_vintages import audit
from forecast_vintages.design import MODELS, STATES
from forecast_vintages.fragility import reversal_distances
from tools.analyze import sign
from validation.replay import METHODS, score


def season(year):
    root = HERE / str(year) if year != 2025 else HERE.parent
    dates = configure(year, root)
    audit.ROOT = root
    folder = root / "data"
    manifest = json.loads((folder / "sources.json").read_text())
    assert (
        history.resolve(folder / "first-parent.csv.gz") == manifest["weekly_snapshots"]
    )
    fc, _ = audit.get_forecasts()
    releases = audit.Releases.load()
    archive = settled(releases)
    rows = []
    skipped = Counter()
    for index, day in enumerate(dates[12:], 12):
        issue = str(day)
        for state in STATES:
            for h in range(4):
                b, e = [fc.get((issue, state, h, m)) for m in MODELS[:2]]
                if not b or not e:
                    skipped["forecast"] += 1
                    continue
                target = str(day + timedelta(weeks=h))
                stamp, early, first = releases.lookup(state, target, "first")
                _, late, final = releases.lookup(state, target, "35d")
                if (
                    first != "available"
                    or final != "available"
                    or stamp >= str(day + timedelta(weeks=h, days=35))
                ):
                    skipped["release"] += 1
                    continue

                def ranking(value, b=b, e=e):
                    return sign(audit.wis(e, value) - audit.wis(b, value))

                base = ranking(early)
                if not base:
                    skipped["tie"] += 1
                    continue
                pool = Counter()
                local = Counter()
                for cutoff, s, value in archive:
                    if cutoff < stamp:
                        pool[value] += 1
                        if state == s:
                            local[value] += 1
                if not pool:
                    skipped["empty history"] += 1
                    continue
                if local.total() < 6:
                    local = pool
                flips = {d: ranking(max(0, early + d)) == -base for d in pool}

                def risk(freq, flips=flips):
                    return round(
                        sum(n for d, n in freq.items() if flips[d]) / freq.total(), 8
                    )

                crossing = min(
                    (z for z in reversal_distances(e, b, early) if z is not None),
                    default=None,
                )
                rows.append(
                    {
                        "index": index,
                        "stamp": stamp,
                        "state": state,
                        "target": target,
                        "horizon": h,
                        "first": early,
                        "observed_reversal": int(ranking(late) == -base),
                        "pooled_score": risk(pool),
                        "state_score": risk(local),
                        "crossing": crossing,
                    }
                )
    assert len(rows) + skipped.total() == 12 * 51 * 4
    return (
        rows,
        dict(skipped),
        {
            f: hashlib.sha256(gzip.decompress((folder / f).read_bytes())).hexdigest()
            for f in ("vintages.csv.gz", "forecasts.csv.gz")
        },
    )


def panel(rows, pct):
    batches = defaultdict(lambda: defaultdict(list))
    for row in rows:
        batches[row["stamp"]][row["state"], row["target"]].append(row)
    obj = score(batches, pct)
    return {k: v for k, v in obj.items() if k != "batches"} | {
        "record_count": sum(map(len, batches.values())),
        "releases": len(batches),
        "flips": sum(r["observed_reversal"] for r in rows),
        "rankings": len(rows),
    }


def compute(args):
    sources = {yr: season(yr) for yr in (2023, 2024, 2025)}
    # Only complete issue weeks enter the harmonised sensitivity.
    weeks = set(range(12, 24))
    for rows, _, _ in sources.values():
        weeks.intersection_update(
            i for i, n in Counter(r["index"] for r in rows).items() if n == 204
        )
    out = []
    for yr, (rows, skip, digests) in sources.items():
        all_scores = [panel(rows, b) for b in (10, 25, 50)]
        if yr == 2025:
            assert all_scores[1]["caught"][1::2] == [95, 89]
        out.append(
            {
                "year": yr,
                "excluded": skip,
                "digests": digests,
                "available": all_scores,
                "common": panel([r for r in rows if r["index"] in weeks], 25),
            }
        )
    return {"methods": METHODS, "common_indices": sorted(weeks), "rows": out}


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)

    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    value = compute(args)
    path = Path(__file__).resolve().parent / "results.json"
    body = json.dumps(value, indent=2, allow_nan=False) + "\n"
    if args.check:
        if json.loads(path.read_text()) != value:
            raise ValueError("Computed results differ from the archive")
    else:
        path.write_text(body)
    print("Verified", len(value["rows"]), "comparisons")
