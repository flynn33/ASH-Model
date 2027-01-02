"""Check the signed area and squared distance separator on drawing records."""
from copy import deepcopy
from fractions import Fraction as Q
from itertools import combinations, product

import pytest

from tools.runic.printed_hull import certificate
from tools.runic.scale_geometry import cases
from tools.runic.shape_measures import _hull


def test_printed_hull_margins_and_input_integrity():
    records, _ = cases()
    before = deepcopy(records)
    result = certificate(records)
    assert records == before
    assert result == dict(separator="3/8", records={
        "I/K-17": dict(limit="upper", bound=-1399, checks=74, diameter_squared_upper=5949),
        "J/K-17": dict(limit="upper", bound=-1450, checks=394, diameter_squared_upper=5800),
        "I/V-17": dict(limit="lower", bound=1612, checks=6, diameter_squared_upper=4212),
        "J/V-17": dict(limit="lower", bound=1749, checks=6, diameter_squared_upper=4105),
    })


def test_extreme_movements_at_every_site():
    records, _ = cases()
    for key, row in certificate(records)["records"].items():
        # In these four records every repeated endpoint is a shared junction.
        case = records[key]
        points = {}
        for seg in case["geometry"]["segments"]:
            for p, r in zip(seg["ends"], case["radii"][seg["id"]], strict=True):
                point = tuple(p)
                points[point] = min(r, points.get(point, r))
        # Work at five times scale to give integral coordinates at the boundary.
        offsets = [(3, 4), (4, -3), (-3, -4), (-4, 3)]
        upper = row["limit"] == "upper"
        limit = Q(3, 8) + Q(row["bound"], 8*row["diameter_squared_upper"])
        for directions in product(offsets, repeat=len(points)):
            moved = [(5*x + dx*r, 5*y + dy*r)
                     for ((x, y), r), (dx, dy) in zip(points.items(), directions, strict=True)]
            hull = _hull(moved)
            area2 = sum((x-u)*(y+v) for (x, y), (u, v) in zip(hull, hull[1:]+hull[:1]))
            d2 = max((x-u)**2 + (y-v)**2 for (x, y), (u, v) in combinations(moved, 2))
            assert 0 < d2 <= 25*row["diameter_squared_upper"]
            margin = 8*area2 - 3*d2
            if upper:
                assert margin <= 25*row["bound"] and Q(area2, d2) <= limit < Q(3, 8)
            else:
                assert margin >= 25*row["bound"] and Q(area2, d2) >= limit > Q(3, 8)


def test_refuse_replacement_or_missing_readings():
    records, _ = cases()
    records["J/V-17"]["geometry"]["gaps"].clear()
    with pytest.raises(ValueError, match="J/V-17"):
        certificate(records)
    del records["I/K-17"]
    with pytest.raises(ValueError, match="I/K-17"):
        certificate(records)
