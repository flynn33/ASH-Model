"""Replay and independent checks of the three-score Kylver comparison."""
from copy import deepcopy
from fractions import Fraction as Q
from itertools import combinations, product
import json
from math import isqrt

import pytest

from tools.runic import length, length_bounds as proof
from tools.runic.invariance import reframe
from tools.runic.scale_geometry import DATA, cases, scale
from tools.runic.shape_measures import measure


@pytest.fixture(scope="module")
def report():
    return length.audit()


def test_replay_and_all_comparisons(report):
    assert (DATA/"length.json").read_text(encoding="utf-8") == json.dumps(
        report, default=str, ensure_ascii=False, indent=2) + "\n"
    assert report["summary"] == dict(readings=15, positions=8, repeated=5, within_pairs=10,
                                    separated_positions=28, separated_readings=95)
    assert {k for k, v in report["between"].items() if v["earlier"] != "separated"} == {
        "06-24", "07-09", "10-17"}
    groups = report["groups"]
    for a, b in combinations(groups, 2):
        row = report["between"][a+"-"+b]
        assert row["joint"] == "separated"
        assert row["reader_pairs"] == len(groups[a])*len(groups[b])
    for pos, keys in groups.items():
        assert report["within"][pos]["joint"] == ("single reading" if len(keys) == 1 else "attainable")
    assert report["within"]["06"]["common_terms"] == [Q(761, 1985), Q(1354, 1985)]


def test_scale_rotation_mirror_subdivision_and_multiplicity(report):
    records = cases()[0]
    for k, row in report["records"].items():
        g = records[k]["geometry"]
        moved = scale(reframe(g, (3, 4, 5), mirror=True), Q(113, 2048), (3, -9))
        assert length.terms(moved) == row["terms"]
        a, b = moved["segments"].pop()["ends"]
        m = [(2*x+5*y)/7 for x, y in zip(a, b)]
        moved["segments"].extend([dict(ends=[a, m]), dict(ends=[b, m])])
        assert length.same_sum(length.terms(moved), row["terms"])
        moved["segments"].append(dict(ends=[a, b]))
        assert not length.same_sum(length.terms(moved), row["terms"])
    for runs in ([], [dict(ends=[(1, 0), (1, 0)])]):
        with pytest.raises(ValueError, match="positive"):
            length.terms(dict(segments=runs))


def test_quadratic_contrasts_as_scalar_expressions(report):
    # Compare the matrix with independently evaluated Cauchy and projection
    # formulas on several integer arrays, up to one positive scale per form.
    records = cases()[0]
    count = 0
    for name in ("06-24", "07-09"):
        cert = report["certificates"][name]
        h, k = cert["h"], cert["k"]
        for key, entry in cert["records"].items():
            upper = entry["sense"] == "below"
            p, _, edges = proof._sites(records[key])
            weights = [Q(isqrt(10000*((p[i][0]-p[j][0])**2+(p[i][1]-p[j][1])**2))+1, 100)
                       for i, j in edges]
            for pair, cycle in product(entry["pairs"], entry["cycles"]):
                a = proof._matrix(p, edges, pair, cycle, h, k, upper)
                ratios = set()
                for t in (0, 1, 13):
                    q = [(x+i*t, y-i*i*t) for i, (x, y) in enumerate(p)]
                    def sq(i, j):
                        return sum((x-y)**2 for x, y in zip(q[i], q[j]))
                    if upper:
                        bound = sum(weights)*sum(sq(i, j)/u for (i, j), u in zip(edges, weights))
                    else:
                        bound = sum(sum((p[i][s]-p[j][s])*(q[i][s]-q[j][s]) for s in (0, 1))/u
                                    for (i, j), u in zip(edges, weights))**2
                    area = sum((q[i][0]-q[j][0])*(q[i][1]+q[j][1])
                               for i, j in zip(cycle, cycle[1:]+cycle[:1]))
                    expected = (1 if upper else -1)*(bound-h*area-k*sq(*pair))
                    flat = [x for point in q for x in point]
                    actual = sum(x*c*y for x, row in zip(flat, a) for c, y in zip(row, flat))
                    ratios.add(Q(actual, expected))
                assert len(ratios) == 1 and min(ratios) > 0
                count += 1
    assert count == 30


@pytest.mark.parametrize("key", ["D/G88-A-10", "E/G88-A-17", "F/G88-A-17"])
def test_cross_and_fork_on_disk_boundaries(key):
    p, r, edges = proof._sites(cases()[0][key])
    for signs in product(((3, 4), (-4, 3), (-3, -4), (4, -3)), repeat=4):
        q = [(5*x+u*s, 5*y+v*s) for (x, y), s, (u, v) in zip(p, r, signs)]
        v = [(q[j][0]-q[i][0], q[j][1]-q[i][1]) for i, j in edges]

        def det(a, b):
            return a[0]*b[1]-a[1]*b[0]

        def dot(a, b):
            return a[0]*b[0]+a[1]*b[1]

        diameter = max(sum((x-y)**2 for x, y in zip(a, b)) for a, b in combinations(q, 2))
        assert diameter == dot(v[0], v[0])
        m = measure(dict(segments=[dict(ends=[q[i], q[j]]) for i, j in edges]))
        h = sum(abs(det(v[0], z)) for z in v[1:])
        assert m["hull"] == Q(h, diameter)
        s = sum(abs(det(x, y)) for x, y in product(v, repeat=2))
        assert (s == 2*h) if len(v) == 2 else (s > 2*h)


def test_reject_uncertified_contrasts_and_incidence():
    records = cases()[0]
    with pytest.raises(ValueError, match="unproved"):
        proof.contrast(records["C/G88-A-06"], 1, Q(1, 2), True)
    with pytest.raises(ValueError, match="wrong incidence"):
        proof.quadrilateral(records["D/G88-A-10"], True)
    case = deepcopy(records["E/G88-A-17"])
    case["radii"]["s2"][1] = 40
    with pytest.raises(ValueError, match="unique diameter"):
        proof.quadrilateral(case, True)
    case = deepcopy(records["E/G88-A-17"])
    case["geometry"]["segments"][1]["ends"][1] = [40, 49]
    with pytest.raises(ValueError, match="convex order"):
        proof.quadrilateral(case, True)
