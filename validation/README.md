# What if one check covers several rankings?

15 release dates · 192 reversals · 143 affected records

Grouping 2,448 provisional rankings by the state and week they share leaves 765 records to check. With 181 slots, the largest individual risk catches 95 reversals. Adding risks within a record catches 89.

![Rank reversals found, Reversals captured out of 192](comparison.svg)

At the 25% budget, the same tied scores permit 87–106 captures for the largest-risk rule and 86–92 for the state sum. Averaging over every tie order gives 96.3 versus 88.7. At 10% the two tie means differ by less than one reversal.

[Interactive comparison](https://limingrui679-design.github.io/flusight-vintage-audit/stress.html) · [Source ranking audit](https://github.com/limingrui679-design/flusight-vintage-audit/blob/main/comparisons/QUEUE.md) · [Replay](replay.py) · [All results](results.json)

## How the comparison works

1. Reconstruct the target week from issue and horizon. Collapse rankings with identical state, target and first release into one review. Require identical first values, unique horizons and a unique release per record. Spend the floor of the selected fraction on each date.
2. Compare proximity to a reversal, the largest state risk, and pooled or local risk summed over linked rankings. The sum estimates expected captures without assuming independent horizons. Each risk uses previously matured revisions. Perfect hindsight uses final labels as a retrospective ceiling only.
3. Break ties by state and target week. Compute exact extrema by filling the cutoff tie in both outcome orders after scoring. The tie mean averages uniformly over all choices at the cutoff. Repeat the comparison after removing each jurisdiction from the eligible queues while retaining the archived risk estimates. The target is editorial review workload in a single season.

[Archived ranking ledger](../comparisons/queue-cases.csv.gz) · [Earlier single-ranking policy](../comparisons/QUEUE.md). Run `python -m comparisons.capacity --check` to reproduce that ledger.

Run from the repository root.

```sh
python validation/replay.py --check
```

## Results by condition

### 25% budget

181 record checks. Random selection would catch 45.5 reversals on average. One check can cover multiple rankings.

| Comparison | Reversals | Records hit | Tied range | Tie mean |
|---|---:|---:|---:|---:|
| Nearest crossing | 71 | 53 | 63–72 | 69.4 |
| Largest single | 95 | 68 | 87–106 | 96.3 |
| Sum pooled | 76 | 53 | 76–76 | 76.0 |
| Sum state | 89 | 56 | 86–92 | 88.7 |
| Perfect hindsight | 162 | 113 | 162–162 | 162.0 |

### 10% budget

74 record checks. Random selection would catch 18.5 reversals on average. One check can cover multiple rankings.

| Comparison | Reversals | Records hit | Tied range | Tie mean |
|---|---:|---:|---:|---:|
| Nearest crossing | 32 | 25 | 28–39 | 33.5 |
| Largest single | 48 | 31 | 43–52 | 47.3 |
| Sum pooled | 36 | 24 | 36–36 | 36.0 |
| Sum state | 47 | 27 | 47–48 | 47.4 |
| Perfect hindsight | 98 | 54 | 98–98 | 98.0 |

### 20% budget

149 record checks. Random selection would catch 37.3 reversals on average. One check can cover multiple rankings.

| Comparison | Reversals | Records hit | Tied range | Tie mean |
|---|---:|---:|---:|---:|
| Nearest crossing | 60 | 44 | 55–69 | 61.2 |
| Largest single | 82 | 56 | 70–91 | 80.7 |
| Sum pooled | 66 | 44 | 66–66 | 66.0 |
| Sum state | 78 | 48 | 76–82 | 78.9 |
| Perfect hindsight | 146 | 97 | 146–146 | 146.0 |

### 33% budget

241 record checks. Random selection would catch 60.5 reversals on average. One check can cover multiple rankings.

| Comparison | Reversals | Records hit | Tied range | Tie mean |
|---|---:|---:|---:|---:|
| Nearest crossing | 85 | 64 | 85–87 | 86.0 |
| Largest single | 118 | 81 | 117–121 | 118.5 |
| Sum pooled | 94 | 66 | 91–94 | 92.5 |
| Sum state | 113 | 75 | 111–119 | 114.5 |
| Perfect hindsight | 178 | 129 | 178–178 | 178.0 |

### 50% budget

375 record checks. Random selection would catch 94.1 reversals on average. One check can cover multiple rankings.

| Comparison | Reversals | Records hit | Tied range | Tie mean |
|---|---:|---:|---:|---:|
| Nearest crossing | 123 | 90 | 119–124 | 121.5 |
| Largest single | 155 | 114 | 150–165 | 155.9 |
| Sum pooled | 131 | 94 | 130–131 | 130.5 |
| Sum state | 144 | 102 | 138–152 | 143.1 |
| Perfect hindsight | 192 | 143 | 192–192 | 192.0 |
