"""Smallest integer reporting revision that strictly reverses a frozen WIS comparison."""

from bisect import bisect_right
from itertools import accumulate
from math import ceil, floor

from .audit import wis


def reversal_distances(ensemble, baseline, observed):
    """Return (down, up); None denotes no strict reversal in that direction."""
    if not isinstance(observed, int) or observed < 0:
        raise ValueError("expected a nonnegative integer observation")
    anchor = wis(ensemble, 0) - wis(baseline, 0)
    prefix = [tuple(accumulate(q, initial=0.0)) for q in (ensemble, baseline)]

    def difference(y):
        # Piecewise-linear WIS difference anchored at zero. Slopes change only at knots.
        parts = []
        for quantiles, sums in zip((ensemble, baseline), prefix, strict=True):
            k = bisect_right(quantiles, y)
            parts.append(k * y - sums[k])
        return anchor + 2 * (parts[0] - parts[1]) / len(ensemble)

    def sign(y):
        value = difference(y)
        return int(value > 1e-8) - int(value < -1e-8)

    initial = sign(observed)
    if not initial:
        return None, None
    endpoints = {0, observed}
    for knot in (*ensemble, *baseline):
        endpoints.update((floor(knot), ceil(knot)))

    # Outside the union of knots both WIS curves have equal slope.
    def first_crossing(steps, direction):
        before = 0
        for after in steps:
            if sign(observed + direction * after) == -initial:
                while after - before > 1:
                    mid = (after + before) // 2
                    if sign(observed + direction * mid) == -initial:
                        after = mid
                    else:
                        before = mid
                return after
            before = after
        return None

    down = sorted(observed - y for y in endpoints if y < observed)
    up = sorted(y - observed for y in endpoints if y > observed)
    return first_crossing(down, -1), first_crossing(up, 1)
