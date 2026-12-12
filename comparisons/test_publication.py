import unittest
from comparisons.publication import eligible


class RevisionHistoryTests(unittest.TestCase):
    def test_same_day_or_future_settlement_is_unavailable_and_small_state_falls_back(
        self,
    ):
        before = [("2026-01-01", "01", i) for i in range(5)] + [("2026-01-02", "02", 7)]
        after = [("2026-02-01", "01", 1000), ("2026-02-20", "02", 999)]
        expected = eligible(before, "2026-02-01", "01")
        self.assertEqual(expected, eligible(before + after, "2026-02-01", "01"))
        self.assertEqual(expected["state"], expected["pooled"])
        self.assertEqual(
            eligible(before + [("2026-01-31", "01", 10)], "2026-02-01", "01")["state"],
            [0, 1, 2, 3, 4, 10],
        )


class PublicArchiveReference(unittest.TestCase):
    def test_winner_revisions_against_brute_force_within_review_radius(self):
        import csv
        import gzip
        from collections import defaultdict
        from forecast_vintages.audit import get_forecasts, Releases, interval_wis
        from forecast_vintages.design import ROOT, MODELS
        from tools.analyze import sign

        forecasts, _ = get_forecasts()
        releases = Releases.load()
        grouping = defaultdict(list)
        with gzip.open(ROOT / "comparisons/publication-cases.csv.gz", "rt") as stream:
            for p in csv.DictReader(stream):
                grouping[p["horizon"], p["method"], p["percentile"]].append(p)
        self.assertEqual(len(grouping), 24)
        from datetime import date, timedelta

        for group in grouping.values():
            for p in (group[0], group[-1]):
                issue, state, h = p["issue"], p["state"], int(p["horizon"])
                end = (date.fromisoformat(issue) + timedelta(weeks=h)).isoformat()
                early = releases.lookup(state, end, "first")[1]
                mature = releases.lookup(state, end, "35d")[1]
                base, ensemble = (
                    forecasts[issue, state, h, name] for name in MODELS[:2]
                )

                def order(y):
                    return sign(interval_wis(ensemble, y) - interval_wis(base, y))

                original = order(early)
                radius = int(p["radius"])
                crossing = any(
                    order(y) == -original
                    for y in range(max(0, early - radius), early + radius + 1)
                )
                self.assertEqual(crossing, bool(int(p["flagged"])))
                self.assertEqual(order(mature) == -original, bool(int(p["reversal"])))
