"""Rotation event boundaries, exact ties and the ARG-01 development records."""
from collections import Counter
from fractions import Fraction as Q

import pytest

from tools.runic.scale_geometry import cases
from tools.runic.slant_frames import outcomes


def test_exact_ties_are_not_open_intervals():
    # Perpendicular runs have opposite signs except at the simultaneous axis tie.
    assert outcomes([(1, 1, 0), (1, -1, 0)]) == ["unresolved", "yes"]
    assert outcomes([(2, 2, 0), (-3, -3, 0)]) == ["no", "unresolved"]
    # A tiny tilt allows a nonempty interval with both signs the same.
    assert outcomes([(1, 1, 0), (1, -1+Q(1, 10**60), 0)]) == ["no", "unresolved", "yes"]


def test_uninformative_disks_and_singletons():
    assert outcomes([(1, 1, 1), (2, 0, 3)]) == ["unresolved"]
    assert outcomes([(1, 0, 9)]) == ["no"]
    assert outcomes([(1, 1, 1), (1, -1, 0)]) == ["unresolved"]
    assert outcomes([(1, 1, 1-Q(1, 10**60)), (1, -1, 0)]) == ["unresolved", "yes"]


@pytest.mark.parametrize("runs", [[], [(0, 0, 0)], [(1, 1, -1)], [(1, 1.0, 0)], [(True, 1, 0)]])
def test_invalid_input(runs):
    with pytest.raises(ValueError):
        outcomes(runs)


def test_sweep_of_all_readings():
    found = {}
    for key, case in cases()[0].items():
        if not case["radii"]:
            continue
        runs = []
        for s in case["geometry"]["segments"]:
            (a, b), (x, y) = s["ends"]
            runs.append((x-a, y-b, sum(case["radii"][s["id"]])))
        answers = outcomes(runs)
        assert answers == outcomes([(-runs[0][0], -runs[0][1], runs[0][2]), *runs[1:]])
        assert answers == outcomes((-x, y, r) for x, y, r in runs)
        assert answers == outcomes((3*x-4*y, 4*x+3*y, 5*r) for x, y, r in runs)
        found[key] = tuple(answers)
    assert Counter(found.values()) == {
        ("yes",): 1, ("no",): 3, ("unresolved",): 1,
        ("unresolved", "yes"): 33, ("no", "unresolved"): 3,
        ("no", "unresolved", "yes"): 11,
    }
    assert found["K/VG207-R-17"] == ("yes",)
    assert found["L/VG207-R-12"] == ("unresolved",)
