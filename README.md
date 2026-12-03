<h1 align="center">FluSight Vintage Audit</h1>

<p align="center"><a href="https://limingrui679-design.github.io/flusight-vintage-audit/"><strong>Open the results explorer</strong></a> · <a href="comparisons/README.md">Reference comparison</a> · <a href=".github/workflows/verify.yml">Verification</a></p>

A score can change after a forecast has been issued because the underlying hospital admission count is revised. This project freezes the forecasts available on each reference date, then evaluates the **same** distributions against the first archived count and the count available five weeks after the target week ended.

**271 of 3,795 matched cases (7.1%) switched winners** between the CDC hub ensemble and its public baseline. Of those, 201 switched to the baseline and 70 to the ensemble. Across the 204 state-by-horizon groups, the ensemble-versus-baseline ordering of **mean** WIS remained the same. The third model mattered: among all three pairs, 32 state-by-horizon comparisons reversed, 29 involving the baseline and UMass-AR2 and three involving UMass-AR2 and the ensemble.

![Share of matched cases changing winner at each horizon, with numerically labelled bars](results/winner-changes.png)

The registered comparison requires all three model submissions to be available. Restricting eligibility to the ensemble and baseline adds 51 cases at the three-week horizon. Two of those switch to the baseline when the outcome matures. Across the four horizons, there are 273 strict reversals in 3,846 pair-eligible cases, compared with 271 in the original 3,795. The cutoff now enforces a publication date strictly after the target week. All 28,712 rows in the frozen release extract already meet that rule. [Pair eligibility and outcome publication](comparisons/pair-eligibility.csv)

## A forecast that changed rank

For Florida's week ending 24 January 2026, the first hub count was 972, published on 28 January. At that value the ensemble scored 237.59 and the baseline 392.47. By 25 February the count was 1,531: the baseline scored 24.34 and the ensemble 88.59. **Lower WIS is better.** Both sets of forecast quantiles stayed the same. Run the example with:

```sh
python -m pip install -r requirements.txt
python -m forecast_vintages --reference 2026-01-24 --state 12 --horizon 0
make verify
make reproduce
```

## Pooled forecast scores

| Model | Mean WIS, first | Mean WIS, five-week cutoff | Empirical 95% coverage, first | Empirical 95% coverage, five-week cutoff |
|---|---:|---:|---:|---:|
| FluSight baseline | 104.10 | 108.19 | 85.3% | 85.3% |
| FluSight ensemble | 67.46 | 72.78 | 89.0% | 88.1% |
| UMass-AR2 | 88.15 | 96.11 | 80.4% | 79.0% |

Each case is an issue week × state/DC × horizon. The 3,795 primary cases represent **1,209 distinct state/target weeks**, of which **947** had a different admission count at the five-week cutoff. Of the 4,896 planned cells, some have missing forecast submissions or conflicting counts within an archived release. Every cell, including exclusions, has an entry in the [availability ledger](results/availability.csv.gz).

## How many admissions separate the two forecasts?

For each matched state, forecast date and horizon, the audit computes the smallest upward or downward revision to the first reported admission count that would strictly reverse the ensemble–baseline WIS ordering. It checks the integer intervals between the models’ quantile knots, including cases with multiple crossings. Brute-force integer scoring independently tests the calculation.

Among 3,795 matched comparisons, a one-admission change in at least one direction could reverse 76 first-release rankings. A change of at most five could reverse 418. By day 35 there were 271 observed strict reversals, including 134 at the zero-week horizon. Every observed reversal reached the calculated threshold in its direction. [By-horizon results](comparisons/revision-thresholds.csv) · [Threshold algorithm](forecast_vintages/fragility.py)

## Reproduce and inspect

- [Study protocol](PROTOCOL.md), [decision memo](REPORTING_MEMO.md), [source definitions and attributions](data/README.md) and [acceptance criteria](QUALITY.md)
- [All 44,958 probabilistic scorecards](results/scorecards.csv.gz), [state-by-horizon rankings](results/state-horizon.csv) and [comparison of initial and revised scores](results/detail.json)
- [Calibration and block-bootstrap intervals](results/summary.json) and [source file hashes](data/sources.json)
- `make sources` rebuilds the compact inputs from the immutable CDC archives. `make reproduce` recomputes the full comparison from those inputs without a network connection. The published [1,405-commit first-parent chain](data/first-parent.csv.gz) identifies the default-branch tree visible at each of the 24 cutoffs. `python -m tools.history --repo /path/to/FluSight-forecast-hub` checks it against a local Git clone covering the season.
