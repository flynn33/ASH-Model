"""Independent stress checks for the tighter between-position enclosures."""
from copy import deepcopy
from fractions import Fraction as Q
from itertools import product

import pytest

from tools.runic import direction_bounds, hull_bounds
from tools.runic.endpoint_model import vertices
from tools.runic.invariance import reframe
from tools.runic.position_limits import bounds
from tools.runic.scale_geometry import cases, scale, scaled_radii
from tools.runic.shape_measures import measure


@pytest.fixture(scope="module")
def sample():
    return {k: c for k, c in cases()[0].items() if "/G88-A-" in k
            and c["status"] == "recorded" and not c["geometry"]["gaps"]}


def test_nested_unchanged_by_rational_similarity(sample):
    saved = deepcopy(sample)
    assert len(sample) == 15
    for c in sample.values():
        result = bounds(c)
        nominal = measure(c["geometry"])
        for key, method in (("direction", direction_bounds), ("hull", hull_bounds)):
            low, high = method.bounds(c)
            a, b = result[key]
            assert low <= a <= nominal[key] <= b <= high
        moved = reframe(c["geometry"], (3, 4, 5), mirror=True)
        transformed = dict(c, geometry=scale(moved, Q(7, 13), (5, -12)),
                           radii=scaled_radii(c["radii"], Q(7, 13)))
        for run in transformed["geometry"]["segments"]:
            run["ends"].reverse()
            transformed["radii"][run["id"]].reverse()
        transformed["geometry"]["segments"].reverse()
        assert bounds(transformed) == result
    assert sample == saved


def test_five_site_limits_and_convex_cycle(sample):
    c = bounds(sample["D/G88-A-06"])
    assert c["direction"][0] == Q(12505, 32768)
    assert c["hull"][1] == Q(12735, 16384)
    assert c["hull"][1] < bounds(sample["E/G88-A-22"])["hull"][0]
    assert c["direction"][0] > bounds(sample["C/G88-A-07"])["direction"][1]


@pytest.mark.parametrize("key", ["D/G88-A-06", "D/G88-A-10", "E/G88-A-22"])
def test_extremal_endpoint_placements(sample, key):
    case = sample[key]
    result = bounds(case)
    sites, edges = vertices(case)
    for shifts in product(((3, 4), (-4, 3), (-3, -4), (4, -3)), repeat=len(sites)):
        points = [(5*x+r*u, 5*y+r*v) for ((x, y), r), (u, v) in zip(sites, shifts, strict=True)]
        runs = [dict(ends=(points[i], points[j])) for i, j in edges]
        score = measure(dict(segments=runs))
        for name, (low, high) in result.items():
            assert low <= score[name] <= high


def test_nominal_collinearity_does_not_force_zero_hull():
    runs = [dict(id="a", ends=[[0, 0], [4, 0]]), dict(id="b", ends=[[4, 0], [8, 0]])]
    case = dict(geometry=dict(segments=runs), radii={"a": [1, 1], "b": [1, 1]})
    result = bounds(case)
    assert result["hull"][0] == 0
    # Two coincident endpoints without a declared common junction may part.
    assert result["hull"][1] >= Q(16, 64)
    case["radii"] = {"a": [0, 0], "b": [0, 0]}
    assert bounds(case) == dict(direction=(0, 0), hull=(0, 0))
    case["radii"].pop("a")
    with pytest.raises(ValueError, match="radii"):
        bounds(case)


def test_larger_cases_retain_previous_enclosures():
    runs = [dict(id=str(i), ends=[[0, 0], [10, i]]) for i in range(7)]
    case = dict(geometry=dict(segments=runs), radii={r["id"]: [1, 1] for r in runs})
    assert bounds(case) == dict(direction=direction_bounds.bounds(case), hull=hull_bounds.bounds(case))


def test_fully_overlapping_disks_retain_previous_enclosures():
    runs = [dict(id=str(i), ends=[[0, 0], [1, i]]) for i in range(6)]
    case = dict(geometry=dict(segments=runs), radii={r["id"]: [9, 9] for r in runs})
    assert bounds(case) == dict(direction=direction_bounds.bounds(case), hull=hull_bounds.bounds(case))
