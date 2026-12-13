# FluSight Vintage Audit

Which provisional forecast scores should an editor revisit as reported hospital admissions mature? Replay CDC FluSight baseline and ensemble rankings against the first released count and the count available 35 days after each target week.

**[Open the revision desk →](https://limingrui679-design.github.io/flusight-vintage-audit/)** · [Original season study](STUDY_GUIDE.md) · [Public source archives](data/README.md)

[![Held-out review frontier comparing three historical revision cutoffs for state and national rules. At the state 75th percentile the editor flags 33.9% of cases and captures 65.1% of later strict reversals.](comparisons/publication.png)](https://limingrui679-design.github.io/flusight-vintage-audit/)

[Compare review priorities at equal daily staffing](https://limingrui679-design.github.io/flusight-vintage-audit/queue.html) · [2,448 case-level rankings](comparisons/QUEUE.md)

**[Group shared records ↗](https://limingrui679-design.github.io/flusight-vintage-audit/stress.html)** · 15 release dates · 192 reversals · 143 affected records

Grouping 2,448 provisional rankings by the state and week they share leaves 765 records to check. With 181 slots, the largest individual risk catches 95 reversals. Adding risks within a record catches 89. [Methods and results](validation/README.md)

**[Compare three seasons ↗](https://limingrui679-design.github.io/flusight-vintage-audit/transfer.html)** · 3 seasons · 6,987 paired rankings · 51 jurisdictions

At a 25% review budget, the largest single risk catches 95 of 192 ranking reversals in 2025–26. The nearest crossing does better in 2023–24, catching 11 of just 16. [Methods and results](transfer/README.md)

## The trade-off over the final 12 issue weeks

| Rule | Cases sent for review | Later reversals captured | Reversals among provisional publications |
| --- | ---: | ---: | ---: |
| Publish immediately | 0 / 2,448 | 0 / 192 | 192 / 2,448 |
| National history, 75th percentile | 1,020 / 2,448 | 112 / 192 | 80 / 1,428 |
| State history, 75th percentile | 829 / 2,448 | 125 / 192 | 67 / 1,619 |
| State history, 90th percentile | 1,520 / 2,448 | 163 / 192 | 29 / 928 |

For each frozen forecast pair, the algorithm locates the nearest revised count that would change its winner. The editor flags a pair if that change fits inside an empirical revision radius estimated from outcomes already mature at its first publication date. At the state 75th percentile, the editor reviewed 33.9% of cases and captured 65.1% of reversals. [Policy design and independent evaluation period](comparisons/PUBLICATION.md) · [All horizons and queue sizes](comparisons/publication-summary.csv)

## Full-season benchmark

Of 3,795 matched state–issue–horizon cases, 271 changed winner between first release and day 35. The ensemble–baseline ordering of mean weighted interval scores held across all 204 state–horizon groups. These figures cover the full study. [Season explorer](https://limingrui679-design.github.io/flusight-vintage-audit/horizons.html) · [Reproducible Florida case and model scores](STUDY_GUIDE.md)

```sh
python -m pip install -r requirements.txt
python -m comparisons.publication
make verify
make reproduce
```
