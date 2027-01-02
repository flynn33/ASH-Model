"""Independent checks of the two-diagonal construction and the shared fork."""
from copy import deepcopy
from fractions import Fraction as Q

import pytest

from tools.runic import position_10_17 as example
from tools.runic.invariance import reframe
from tools.runic.scale_geometry import cases, scale
from tools.runic.shape_measures import measure


def test_crossing_and_both_forks():
    records = cases()[0]
    original = deepcopy(records)
    w = example.certificate(records)
    d, h = Q(127684, 445269), Q(55702, 193205)
    assert (w["direction"], w["hull"]) == (d, h)
    lo, hi = w["a_bracket"]
    assert (1+lo)**2 < w["radicand"] == 2*h/d - 2*h - h*h < (1+hi)**2
    assert records == original
    for label in ("right", "other"):
        g = example._fork(records[w[label]])
        assert g["contacts"][0]["point"] == list(w["fork"][0])
        assert [s["ends"] for s in g["segments"]] == [[list(w["fork"][0]), list(p)] for p in w["fork"][1:]]
        actual = measure(g)
        assert (actual["direction"], actual["hull"]) == (d, h)
    c = records[w["left"]]
    for a in (lo, (lo+hi)/2, hi):
        g = example._cross(c, h, a)
        (p, q), (u, v) = [s["ends"] for s in g["segments"]]
        assert [(x+y)/2 for x, y in zip(u, v)] == g["contacts"][0]["point"] == [34, 113]
        assert [307*x+303*y for x, y in zip(p, q)] == [610*z for z in w["center"]]
        for s, moved in zip(c["geometry"]["segments"], g["segments"], strict=True):
            for x, y, r in zip(s["ends"], moved["ends"], c["radii"][s["id"]], strict=True):
                assert sum((i-j)**2 for i, j in zip(x, y)) < r*r
        actual = measure(scale(reframe(g, (3, 4, 5), mirror=True), Q(37, 103)))
        assert actual["hull"] == h
        assert actual["direction"] == 2*h/(2*h+(1+a)**2+h**2)


@pytest.mark.parametrize("key", [example.LEFT, example.RIGHT, example.OTHER])
def test_reject_other_supports(key):
    records = cases()[0]
    records[key]["radii"]["s1"][0] += 1
    with pytest.raises(ValueError, match="original reading"):
        example.certificate(records)
