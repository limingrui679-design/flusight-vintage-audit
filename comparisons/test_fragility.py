import random
import unittest

from forecast_vintages.audit import wis
from forecast_vintages.design import LEVELS
from forecast_vintages.fragility import reversal_distances
from tools.analyze import sign


class ReversalTest(unittest.TestCase):
    def test_all_integer_observations_against_independent_scores(self):
        rng = random.Random(174)
        for rep in range(50):
            first, second = [
                sorted(rng.randrange(0, 60) / 3 for _ in LEVELS) for _ in range(2)
            ]
            if rep == 0:
                second = first
            scores = [sign(wis(first, y) - wis(second, y)) for y in range(25)]
            for origin in (0, 3, 9, 18, 24):
                flips = [
                    y
                    for y, s in enumerate(scores)
                    if scores[origin] and s == -scores[origin]
                ]
                expected = (
                    min((origin - y for y in flips if y < origin), default=None),
                    min((y - origin for y in flips if y > origin), default=None),
                )
                self.assertEqual(reversal_distances(first, second, origin), expected)
