"""Regression checks for inherited uncertainty and the independence control."""
from collections import Counter
from copy import deepcopy
from fractions import Fraction as Q

import pytest

from tools.runic.scale_geometry import cases, scale, scaled_radii
from tools.runic.subdivision import _chain, analyze


@pytest.fixture(scope="module")
def records():
    return cases()[0]


def test_exact_interpolation_and_shared_endpoint_errors():
    ends = [(0, 2), (8, 7)]
    chain = list(_chain(ends, [1, 4], 3))
    assert chain == [((0, 2), 1), ((Q(8, 3), Q(11, 3)), 2),
                     ((Q(16, 3), Q(16, 3)), 3), ((8, 7), 4)]
    # Opposite endpoint movements attain (1 + 4)/3 displacement error on every child.
    moved = list(_chain([(-1, 2), (12, 7)], [1, 4], 3))
    errors = [q[0]-p[0] for (p, _), (q, _) in zip(chain, moved, strict=True)]
    assert [v-u for u, v in zip(errors, errors[1:])] == [Q(5, 3)]*3


def test_tiwaz_and_single_run(records):
    # F's right arm has dx=20/3 per third, greater than 8/3 but less than 4 + 4.
    assert analyze(records["F/G88-A-17"], 3) == dict(
        inherited="yes", independent="unresolved", children=9, lost_signs=7)
    assert analyze(records["E/G88-A-17"], 3)["independent"] == "yes"
    # A single original run cannot have both slants, even if its own sign is unknown.
    assert analyze(records["A/G88-A-11"], 2) == dict(
        inherited="no", independent="unresolved", children=2, lost_signs=0)


@pytest.mark.parametrize("parts,losses,control", [
    (2, 107, {"yes": 25, "no": 3, "unresolved": 24}),
    (3, 304, {"yes": 17, "unresolved": 35}),
])
def test_full_sample(records, parts, losses, control):
    sample = [case for case in records.values() if case["radii"]]
    original = deepcopy(sample)
    rows = [analyze(case, parts) for case in sample]
    assert sample == original and len(rows) == 52
    assert sum(r["children"] for r in rows) == 241*parts
    assert sum(r["lost_signs"] for r in rows) == losses
    assert Counter(r["inherited"] for r in rows) == {"yes": 33, "no": 7, "unresolved": 12}
    assert Counter(r["independent"] for r in rows) == control
    for case, result in zip(sample, rows, strict=True):
        other = dict(case, geometry=scale(case["geometry"], Q(7, 3), (-2, 5)),
                     radii=scaled_radii(case["radii"], Q(7, 3)))
        for run in other["geometry"]["segments"]:
            run["ends"].reverse()
            other["radii"][run["id"]].reverse()
        assert analyze(other, parts) == result


def test_invalid_partition_or_missing_support(records):
    for parts in (True, 0, 1, -2, 2.5):
        with pytest.raises(ValueError, match="equal parts"):
            analyze(records["F/G88-A-17"], parts)
    with pytest.raises(ValueError, match="radii"):
        analyze(records["grid/F"], 2)
