"""Replay the observation versions and submitted forecast scores for one archived case."""

import argparse
from datetime import date, timedelta

from .audit import VINTAGES, Releases, get_forecasts, score
from .design import DATES, MODELS, STATES


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--reference", type=date.fromisoformat, required=True)
    p.add_argument("--state", required=True, choices=STATES, metavar="FIPS")
    p.add_argument("--horizon", type=int, choices=range(4), required=True)
    a = p.parse_args()
    if a.reference not in DATES:
        p.error("reference must be a registered Saturday from 2025-11-01 to 2026-04-11")
    end = str(a.reference + timedelta(weeks=a.horizon))
    targets = Releases.load()
    pred, errors = get_forecasts()
    print(
        f"Archived forecasts issued for {a.reference}, FIPS {a.state}, target week ending {end}"
    )
    print("Vintage    Released      Count   " + "  ".join(MODELS))
    for v in VINTAGES:
        d, y, status = targets.lookup(a.state, end, v)
        if status != "available":
            print(f"{v:8}   {d or '-':10}  {status}")
            continue
        values = []
        for m in MODELS:
            key = (str(a.reference), a.state, a.horizon, m)
            values.append(
                f"{score(pred[key], y)[0]:10.2f}"
                if key in pred
                else errors.get(key, "missing")
            )
        print(f"{v:8}   {d:10}  {y:6}   " + "  ".join(values))
    print("WIS is measured in admission counts. Lower values score better.")


if __name__ == "__main__":
    main()
