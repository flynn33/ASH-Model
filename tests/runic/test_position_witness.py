"""Independently check the common placement of Kylver C06, D06 and E24."""
from copy import deepcopy
from fractions import Fraction as Q
from itertools import combinations, pairwise, product

import pytest

from tools.runic.position_witness import certificate
from tools.runic.scale_geometry import cases
from tools.runic.shape_measures import measure


def _supported(case, lines):
    sites = {}
    for s, ends in zip(case["geometry"]["segments"], lines, strict=True):
        for p, q, r in zip(s["ends"], ends, case["radii"][s["id"]], strict=True):
            assert sites.setdefault(tuple(p), q) == q
            assert sum((x-y)**2 for x, y in zip(p, q)) < Q(24, 25)*r*r


def test_six_runs_by_direct_products_and_polygon():
    records = cases()[0]
    saved = deepcopy(records)
    w = certificate(records)
    assert records == saved
    lines = [*pairwise(w["chain"]), w["diagonal"]]
    _supported(records[w["right"]], lines)
    vectors = [(u-x, v-y) for (x, y), (u, v) in lines]
    cross = sum(abs(x*v-y*u) for (x, y), (u, v) in product(vectors, repeat=2))
    dot = sum(abs(x*u+y*v) for (x, y), (u, v) in product(vectors, repeat=2))
    assert (cross, dot) == (43157, Q(881757, 16))
    assert w["direction"] == cross/(cross+dot) == Q(690512, 1572269)
    points = w["chain"] + w["diagonal"]
    hull = [points[i] for i in (2, 1, 0, 6, 5, 7)]
    edges = list(pairwise(hull + hull[:1]))
    for (x, y), (u, v) in edges:
        assert all((u-x)*(b-y) >= (v-y)*(a-x) for a, b in points)
    area2 = sum((x-u)*(y+v) for (x, y), (u, v) in edges)
    d2 = max((x-u)**2+(y-v)**2 for (x, y), (u, v) in combinations(points, 2))
    assert (area2, d2) == (Q(50371, 4), Q(87841, 4))
    assert w["hull"] == area2/d2 == Q(50371, 87841)
    original = records[w["right"]]["geometry"]["segments"]
    for pair, key in (([s["ends"] for s in original[-2:]], "original_intersection"),
                      (lines[-2:], "moved_intersection")):
        for (a, b), name in zip(pair, ("s5", "s6")):
            t = w[key][name]
            assert 0 < t < 1
            assert tuple(x+t*(y-x) for x, y in zip(a, b)) == w[key]["point"]


def test_both_bends_bracket_the_same_exact_root():
    records = cases()[0]
    w = certificate(records)
    h, d, rad = w["hull"], w["direction"], w["radicand"]
    assert d*(2*h + rad + 4*h*h) == 2*h
    lo, hi = w["t_bracket"]
    assert (1-2*hi)**2 < rad < (1-2*lo)**2
    p, q = w["tips"]
    for t in (lo, (lo+hi)/2, hi):
        m = p[0] + 8*t - Q(83, 2)*h, p[1] + Q(83, 2)*t + 8*h
        first = tuple((4*a+b)/5 for a, b in zip(p, m))
        last = tuple((a+b)/2 for a, b in zip(m, q))
        for key, sites in [(w["left"], [p, m, q]), (w["subdivided"], [p, first, m, last, q])]:
            lines = list(pairwise(sites))
            _supported(records[key], lines)
            actual = measure(dict(segments=[dict(ends=ends) for ends in lines]))
            assert actual["hull"] == h
            assert actual["direction"] == 2*h/(2*h + (1-2*t)**2 + 4*h*h)
            if t == lo:
                assert actual["direction"] < d
            if t == hi:
                assert actual["direction"] > d


@pytest.mark.parametrize("key", ["C/G88-A-06", "D/G88-A-06", "E/G88-A-24"])
def test_refuse_replacements(key):
    records = cases()[0]
    records[key]["radii"]["s1"][0] = 0
    with pytest.raises(ValueError, match="original reading"):
        certificate(records)
