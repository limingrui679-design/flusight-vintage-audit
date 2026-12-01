"""Re-score each observed forecast with the quantile-loss form and a scikit-learn reference."""

import numpy as np
import pandas as pd
from sklearn.metrics import mean_pinball_loss

from forecast_vintages.audit import get_forecasts
from forecast_vintages.design import LEVELS


def measure():
    table = pd.read_csv("results/scorecards.csv.gz", dtype={"location": str})
    forecasts, _ = get_forecasts()
    rows = []
    for (vintage, model, horizon), g in table.groupby(["vintage", "model", "horizon"]):
        predicted = np.array(
            [
                forecasts[(r.reference_date, r.location, r.horizon, r.model)]
                for r in g.itertuples()
            ]
        )
        observed = g.observed.to_numpy()
        difference = observed[:, None] - predicted
        by_case = 2 * np.maximum(
            difference * np.array(LEVELS), difference * (np.array(LEVELS) - 1)
        ).mean(axis=1)
        reference = 2 * np.mean(
            [
                mean_pinball_loss(observed, predicted[:, j], alpha=q)
                for j, q in enumerate(LEVELS)
            ]
        )
        largest = float(np.abs(by_case - g.wis.to_numpy()).max())
        if largest > 1e-6 or abs(reference - g.wis.mean()) > 1e-6:
            raise ValueError((vintage, model, horizon, largest))
        rows.append(
            [
                vintage,
                model,
                horizon,
                len(g),
                round(g.wis.mean(), 8),
                round(reference, 8),
                round(largest, 12),
            ]
        )
    return [
        "vintage",
        "model",
        "horizon",
        "scored_cases",
        "archived_mean_wis",
        "sklearn_mean_wis",
        "maximum_case_difference",
    ], rows


if __name__ == "__main__":
    import csv
    import sys

    columns, records = measure()
    output = csv.writer(sys.stdout, lineterminator="\n")
    output.writerow(columns)
    output.writerows(records)
