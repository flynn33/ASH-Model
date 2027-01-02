"""Replay and stress the hull enclosure, including changes of hull vertices."""
from copy import deepcopy
from fractions import Fraction as Q
from itertools import product

import pytest

from tools.runic.hull_bounds import bounds
from tools.runic.invariance import reframe
from tools.runic.scale_geometry import cases, scale, scaled_radii
from tools.runic.shape_measures import measure


def reading(points, radius=1):
    runs = [dict(id=f"s{i}", ends=list(points[i:i+2])) for i in range(0, len(points), 2)]
    return dict(geometry=dict(segments=runs, contacts=[], gaps=[]),
                radii={s["id"]: [radius, radius] for s in runs})


def test_rectangle_by_hand_and_zero_radii():
    # Diagonal 20 and adjacent sides 12,16. Double area loses at most 4*(20+1).
    # Outer rectangles total 56, sectors at most 22/7. Diameter lies in [18,22].
    rectangle = [(0, 0), (12, 0), (12, 16), (0, 16)]
    assert bounds(reading(rectangle)) == (Q(300, 22**2), (384 + 2*(56 + Q(22, 7))) / 18**2)
    assert bounds(reading(rectangle, 0)) == (Q(24, 25), Q(24, 25))
    # The hull ratio need not be a fraction of one.
    octagon = [(5, 0), (3, 4), (0, 5), (-3, 4), (-5, 0), (-3, -4), (0, -5), (3, -4)]
    assert bounds(reading(octagon, 0)) == (Q(7, 5), Q(7, 5))


@pytest.mark.parametrize("points", [
    [(0, 0), (12, 0), (12, 16), (0, 16)],
    [(0, 0), (10, 0), (3, 0), (7, 0)],
    [(0, 0), (10, 0), (5, 1), (5, 10)],
])
def test_all_integer_unit_disk_movements(points):
    low, high = bounds(reading(points))
    shifts = [(0, 0), (0, 1), (0, -1), (1, 0), (-1, 0)]
    for errors in product(shifts, repeat=4):
        moved = [(x+u, y+v) for (x, y), (u, v) in zip(points, errors, strict=True)]
        assert low <= measure(reading(moved)["geometry"])["hull"] <= high


def test_possible_collapse_and_missing_support():
    assert bounds(reading([(0, 0), (1, 0)])) == (0, 0)
    assert bounds(reading([(0, 0), (1, 0), (0, 1), (1, 1)])) == (0, 2)
    with pytest.raises(ValueError):
        bounds(cases()[0]["grid/G"])
    with pytest.raises(ValueError):
        bounds(reading([(1, 0), (2, 0)], -1))


def test_all_readings_and_rational_similarities():
    records = cases()[0]
    sample = [r for r in records.values() if r["radii"]]
    assert len(sample) == 52
    saved = deepcopy(sample)
    for case in sample:
        low, high = bounds(case)
        assert isinstance(low, Q) and isinstance(high, Q)
        assert 0 <= low <= measure(case["geometry"])["hull"] <= high <= 2
        g = reframe(case["geometry"], (3, 4, 5), mirror=True)
        other = dict(case, geometry=scale(g, Q(7, 3), (11, -5)),
                     radii=scaled_radii(case["radii"], Q(7, 3)))
        assert bounds(other) == (low, high)
    assert sample == saved
