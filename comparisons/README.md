# Reference comparison

The published FluSight scorecard is cross-checked against scikit-learn’s quantile pinball-loss reference. Twice the mean loss across all 23 quantiles equals the weighted interval score used in the case.

[Measured comparison](results.csv) · [Implementation](benchmark.py)

## Result

The 44,958 archived score rows reconcile with the independently computed individual scores. Mean scores are separately checked with scikit-learn in 48 combinations of truth vintage, reporting horizon and model.

The comparison makes the distinction between validating the scoring formula and choosing a truth vintage testable. A different outcome vintage can reverse a forecast comparison even when both implementations agree exactly on the score definition.

## Reproduce

The row-level tolerance is 0.000001 WIS to accommodate printed precision; the actual maximum is included for every group.

Install the reference environment with `python -m pip install -r comparisons/requirements.txt`. From the repository root, run `python -m comparisons.check`. The command recomputes every row of the public comparison.

[Upstream project](https://github.com/scikit-learn/scikit-learn) · [Upstream source snapshot inspected](https://github.com/scikit-learn/scikit-learn/tree/9fc8a9773da00e68b58521dd209c7feb32eaddd6)

### How many admissions separate the two forecasts?

Rebuild the [published results](revision-thresholds.csv) from the repository root.

```sh
python -m comparisons.revision_thresholds
```

### Pair eligibility and outcome publication

The registered comparison requires all three model submissions to be available. Restricting eligibility to the ensemble and baseline adds 51 cases at the three-week horizon. Two of those switch to the baseline when the outcome matures. Across the four horizons, there are 273 strict reversals in 3,846 pair-eligible cases, compared with 271 in the original 3,795. The cutoff now enforces a publication date strictly after the target week. All 28,712 rows in the frozen release extract already meet that rule. [Measured table](pair-eligibility.csv) · [Reproduction code](pair_eligibility.py)
