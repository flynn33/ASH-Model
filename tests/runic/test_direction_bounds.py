"""Check direction enclosures using exact coordinates and independent pair scores."""
from copy import deepcopy
from fractions import Fraction as Q
from itertools import product

import pytest

from tools.runic.direction_bounds import bounds
from tools.runic.invariance import reframe
from tools.runic.scale_geometry import cases, scale, scaled_radii
from tools.runic.shape_measures import measure


def _pair(first, second, radius):
    runs = [dict(id=k, ends=[(0, 0), v]) for k, v in zip("ab", (first, second))]
    return dict(geometry=dict(segments=runs), radii={k: [radius, radius] for k in "ab"})


def test_fixed_vectors_singletons_and_possible_collapse():
    assert bounds(_pair((3, 0), (0, 3), 0)) == (Q(1, 2),)*2
    assert bounds(_pair((3, 0), (0, 4), 0)) == (Q(24, 49),)*2
    assert bounds(_pair((3, 0), (4, 0), 0)) == (0, 0)
    # The supports admit both parallel and perpendicular pairs. A placement
    # where the runs collapse does not have to be assigned a numeric score.
    case = _pair((1, 0), (0, 1), 1)
    assert bounds(case) == (0, Q(1, 2))
    case["geometry"]["segments"].pop()
    case["radii"].pop("b")
    assert bounds(case) == (0, 0)


@pytest.mark.parametrize("second", [(60, 0), (0, 60)])
def test_two_moving_runs_with_sign_changes(second):
    # In one case det changes sign, in the other dot. Each point may move
    # independently because the coincident starts have no declared junction.
    low, high = bounds(_pair((200, 5), second, 5))
    assert high < Q(1, 2)
    shifts = [(0, 0), (0, 5), (0, -5), (5, 0), (-5, 0),
              (3, 4), (-3, 4), (3, -4), (-3, -4)]
    for a, b, c, d in product(shifts, repeat=4):
        x, y = 200+b[0]-a[0], 5+b[1]-a[1]
        u, v = second[0]+d[0]-c[0], second[1]+d[1]-c[1]
        s = 2*abs(x*v-y*u)
        t = x*x + y*y + u*u + v*v + 2*abs(x*u+y*v)
        assert low <= Q(s, s+t) <= high


def test_apex_error_is_shared_before_bounding():
    case = cases()[0]["E/G88-A-17"]
    low, high = bounds(case)
    assert low <= Q(968, 3827) <= high  # Move the entire apex four units left.
    relaxed = deepcopy(case)
    relaxed["geometry"]["contacts"][0]["alternatives"].append("crossing")
    outer_low, outer_high = bounds(relaxed)
    assert outer_low < low < high < outer_high
    case["radii"]["s1"][0] += 1  # Other incident disks still limit the apex.
    assert bounds(case) == (low, high)


def test_all_readings_and_exact_similarities():
    records = [c for c in cases()[0].values() if c["radii"]]
    assert len(records) == 52
    for case in records:
        saved = deepcopy(case)
        lo, hi = bounds(case)
        assert isinstance(lo, Q) and isinstance(hi, Q)
        assert 0 <= lo <= measure(case["geometry"])["direction"] <= hi <= Q(1, 2)
        g = reframe(case["geometry"], (3, 4, 5), mirror=True)
        factor = Q(5, 17)
        moved = dict(case, geometry=scale(g, factor, (1, -2)),
                     radii=scaled_radii(case["radii"], factor))
        run = moved["geometry"]["segments"][0]
        run["ends"].reverse()
        moved["radii"][run["id"]].reverse()
        moved["geometry"]["segments"].reverse()
        assert bounds(moved) == (lo, hi)
        assert case == saved


def test_reject_undefined_nominal_data_or_missing_support():
    for bad in [_pair((0, 0), (1, 0), 1), _pair((0, 1), (1, 0), -1),
                cases()[0]["grid/F"]]:
        with pytest.raises(ValueError):
            bounds(bad)
