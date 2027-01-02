"""Direct product, cyclic area and displacement checks for D07 and C09."""
from copy import deepcopy
from fractions import Fraction as Q
from itertools import combinations, pairwise, product

import pytest

from tools.runic.position_07_09 import certificate
from tools.runic.scale_geometry import cases


def _scores(lines, cycle):
    vectors = [(u-x, v-y) for (x, y), (u, v) in lines]
    s = sum(abs(x*v-y*u) for (x, y), (u, v) in product(vectors, repeat=2))
    t = sum(abs(x*u+y*v) for (x, y), (u, v) in product(vectors, repeat=2))
    points = [p for ends in lines for p in ends]
    hull = [points[i] for i in cycle]
    edges = list(pairwise(hull + hull[:1]))
    for (x, y), (u, v) in edges:
        assert all((u-x)*(b-y) >= (v-y)*(a-x) for a, b in points)
    area2 = sum((x-u)*(y+v) for (x, y), (u, v) in edges)
    d2 = max((x-u)**2+(y-v)**2 for (x, y), (u, v) in combinations(points, 2))
    return s/(s+t), area2/d2


def test_equal_scores_and_all_incident_supports():
    records = cases()[0]
    saved = deepcopy(records)
    w = certificate(records)
    assert records == saved
    target = Q(1654326, 7111079), Q(1319212, 2549893)
    assert (w["direction"], w["hull"]) == target
    assert _scores(w["left_lines"], [0, 4, 3, 7]) == target
    assert _scores(w["right_lines"], [0, 2, 5, 3, 1, 4]) == target
    for side in ("left", "right"):
        case = records[w[side]]
        sites = {}
        for s, ends in zip(case["geometry"]["segments"], w[side+"_lines"], strict=True):
            assert ends[0] != ends[1]
            for p, q, r in zip(s["ends"], ends, case["radii"][s["id"]], strict=True):
                assert sites.setdefault(tuple(p), q) == q
                assert sum((x-y)**2 for x, y in zip(p, q)) <= Q(769, 800)*r*r
        assert len({tuple(v) for v in sites.values()}) == len(sites)


def test_geometric_intersections_differ_from_annotations():
    records = cases()[0]
    w = certificate(records)
    assert w["original_s3_parameters"] == dict(s1=Q(3, 703), s2=Q(1177, 1168))
    assert w["moved_s3_parameters"] == dict(s1=Q(60260, 753453), s2=Q(621121, 674055))
    s1, s2, (a, b) = w["right_lines"]
    for (c, d), t in zip((s1, s2), w["moved_s3_parameters"].values(), strict=True):
        assert 0 < t < 1
        x, y = [u + t*(v-u) for u, v in zip(a, b)]
        assert min(c[1], d[1]) < y < max(c[1], d[1])
        assert (y-c[1])*(d[0]-c[0]) == (x-c[0])*(d[1]-c[1])


@pytest.mark.parametrize("key", ["D/G88-A-07", "C/G88-A-09"])
def test_reject_changed_inputs(key):
    records = cases()[0]
    records[key]["geometry"]["contacts"][0]["alternatives"] = ["junction"]
    with pytest.raises(ValueError, match="original reading"):
        certificate(records)
