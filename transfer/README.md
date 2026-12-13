# Which rankings deserve a second look?

3 seasons · 6,987 paired rankings · 51 jurisdictions

At a 25% review budget, the largest single risk catches 95 of 192 ranking reversals in 2025–26. The nearest crossing does better in 2023–24, catching 11 of just 16.

![Share of reversed rankings identified, Caught (%)](comparison.svg)

A record can resolve multiple rankings. The common window keeps only nine issue weeks complete in all three seasons. Missing files, delayed releases and the sharp change in reversal counts all affect comparison.

[Interactive comparison](https://limingrui679-design.github.io/flusight-vintage-audit/transfer.html) · [Upstream archive](https://github.com/cdcepi/FluSight-forecast-hub/tree/0d6fb61fb85ab367882cc6cb37f43c01a93294a3) · [Replay](replay.py) · [All results](results.json)

## How the comparison works

1. Reconstruct each Saturday close from the first-parent history. Compare two archived score rankings at first publication and day 35. Weeks 1–12 supply context and weeks 13–24 are eligible for testing.
2. Rank distinct jurisdiction and target-week records within each publication date. Estimate revision risk using only records whose day-35 cutoff preceded that date. Use pooled history until a jurisdiction has six records.
3. Spend the integer part of each release budget. Compare deterministic counts with expected counts over uniform tie orders and the attainable range. Hindsight ranks by realised flips and serves only as a ceiling.

[2023–24 source lock](2023/data/sources.json) · [2024–25 source lock](2024/data/sources.json) · [2025–26 lock](../data/sources.json). Derived from the CDC FluSight forecast hub and contributing teams, with attribution under the upstream licence. The derived files retain the two archived models and 23 levels.

Run `python transfer/prepare.py PATH_TO_UPSTREAM_GIT` with the pinned first-parent history to verify the two earlier extracts. The 2023–24 evaluation lacks 153 eligible release pairs. The 2024–25 evaluation lacks 204 forecasts from the January 25 issue. Every other eligible issue is retained in the available-case result. Data digests and denominators are in the download.

Run from the repository root.

```sh
python transfer/replay.py --check
```

## Results by condition

### 2025–26 · 25%

181 checks for 765 records. 192 reversals in 2,448 comparisons. Ranges vary tie order.

| Comparison | Count | Tie mean | Tie range |
|---|---:|---:|---:|
| Nearest crossing | 71 | 69.38 | 63–72 |
| Largest single | 95 | 96.29 | 87–106 |
| Sum pooled | 76 | 76.00 | 76–76 |
| Sum state | 89 | 88.73 | 86–92 |
| Perfect hindsight | 162 | 162 | 162–162 |

### 2024–25 · 25%

168 checks for 714 records. 40 reversals in 2,244 comparisons. Ranges vary tie order.

| Comparison | Count | Tie mean | Tie range |
|---|---:|---:|---:|
| Nearest crossing | 21 | 20.50 | 20–21 |
| Largest single | 22 | 21.64 | 20–27 |
| Sum pooled | 18 | 18 | 18–18 |
| Sum state | 21 | 21.09 | 20–27 |
| Perfect hindsight | 40 | 40 | 40–40 |

### 2023–24 · 25%

156 checks for 663 records. 16 reversals in 2,295 comparisons. Ranges vary tie order.

| Comparison | Count | Tie mean | Tie range |
|---|---:|---:|---:|
| Nearest crossing | 11 | 10.67 | 10–11 |
| Largest single | 9 | 8.66 | 8–14 |
| Sum pooled | 9 | 9 | 9–9 |
| Sum state | 8 | 8.55 | 8–13 |
| Perfect hindsight | 16 | 16 | 16–16 |

### 2025–26 · 10%

74 checks for 765 records. 192 reversals in 2,448 comparisons. Ranges vary tie order.

| Comparison | Count | Tie mean | Tie range |
|---|---:|---:|---:|
| Nearest crossing | 32 | 33.50 | 28–39 |
| Largest single | 48 | 47.27 | 43–52 |
| Sum pooled | 36 | 36 | 36–36 |
| Sum state | 47 | 47.40 | 47–48 |
| Perfect hindsight | 98 | 98 | 98–98 |

### 2024–25 · 10%

70 checks for 714 records. 40 reversals in 2,244 comparisons. Ranges vary tie order.

| Comparison | Count | Tie mean | Tie range |
|---|---:|---:|---:|
| Nearest crossing | 10 | 11.07 | 9–13 |
| Largest single | 17 | 16.04 | 14–19 |
| Sum pooled | 7 | 7 | 7–7 |
| Sum state | 12 | 12.00 | 12–12 |
| Perfect hindsight | 37 | 37 | 37–37 |

### 2023–24 · 10%

65 checks for 663 records. 16 reversals in 2,295 comparisons. Ranges vary tie order.

| Comparison | Count | Tie mean | Tie range |
|---|---:|---:|---:|
| Nearest crossing | 4 | 5.58 | 0–9 |
| Largest single | 5 | 5.44 | 5–7 |
| Sum pooled | 7 | 7 | 7–7 |
| Sum state | 5 | 4.38 | 3–6 |
| Perfect hindsight | 16 | 16 | 16–16 |

### 2025–26 · 50%

375 checks for 765 records. 192 reversals in 2,448 comparisons. Ranges vary tie order.

| Comparison | Count | Tie mean | Tie range |
|---|---:|---:|---:|
| Nearest crossing | 123 | 121.52 | 119–124 |
| Largest single | 155 | 155.92 | 150–165 |
| Sum pooled | 131 | 130.50 | 130–131 |
| Sum state | 144 | 143.12 | 138–152 |
| Perfect hindsight | 192 | 192 | 192–192 |

### 2024–25 · 50%

350 checks for 714 records. 40 reversals in 2,244 comparisons. Ranges vary tie order.

| Comparison | Count | Tie mean | Tie range |
|---|---:|---:|---:|
| Nearest crossing | 31 | 31.00 | 31–31 |
| Largest single | 31 | 30.40 | 24–40 |
| Sum pooled | 33 | 33 | 33–33 |
| Sum state | 31 | 29.79 | 23–40 |
| Perfect hindsight | 40 | 40 | 40–40 |

### 2023–24 · 50%

325 checks for 663 records. 16 reversals in 2,295 comparisons. Ranges vary tie order.

| Comparison | Count | Tie mean | Tie range |
|---|---:|---:|---:|
| Nearest crossing | 14 | 13.75 | 13–14 |
| Largest single | 11 | 11.57 | 9–16 |
| Sum pooled | 12 | 12 | 12–12 |
| Sum state | 11 | 11.57 | 9–16 |
| Perfect hindsight | 16 | 16 | 16–16 |

### 2025–26 · matched weeks

145 checks for 612 records. 147 reversals in 1,836 comparisons. Ranges vary tie order.

| Comparison | Count | Tie mean | Tie range |
|---|---:|---:|---:|
| Nearest crossing | 56 | 53.38 | 47–57 |
| Largest single | 70 | 72.83 | 66–81 |
| Sum pooled | 59 | 59 | 59–59 |
| Sum state | 69 | 70.00 | 69–72 |
| Perfect hindsight | 128 | 128 | 128–128 |

### 2024–25 · matched weeks

144 checks for 612 records. 36 reversals in 1,836 comparisons. Ranges vary tie order.

| Comparison | Count | Tie mean | Tie range |
|---|---:|---:|---:|
| Nearest crossing | 19 | 18.50 | 18–19 |
| Largest single | 20 | 19.64 | 18–25 |
| Sum pooled | 16 | 16 | 16–16 |
| Sum state | 20 | 20.09 | 19–26 |
| Perfect hindsight | 36 | 36 | 36–36 |

### 2023–24 · matched weeks

144 checks for 612 records. 12 reversals in 1,836 comparisons. Ranges vary tie order.

| Comparison | Count | Tie mean | Tie range |
|---|---:|---:|---:|
| Nearest crossing | 7 | 7 | 7–7 |
| Largest single | 9 | 8.25 | 8–11 |
| Sum pooled | 7 | 7 | 7–7 |
| Sum state | 8 | 8.14 | 8–10 |
| Perfect hindsight | 12 | 12 | 12–12 |
