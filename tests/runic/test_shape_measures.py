"""Invariance, boundary and information-loss checks for nominal geometry."""
from copy import deepcopy
from fractions import Fraction as Q

import pytest

from tools.runic.scale_geometry import cases
from tools.runic.shape_measures import measure


def geometry(*runs):
    return {"segments": [{"ends": ends} for ends in runs]}


def test_subdivision_and_similarity_on_all_saved_segments():
    records, _ = cases()
    assert len(records) == 61
    for record in records.values():
        original = record["geometry"]
        values = measure(original)
        assert isinstance(values["direction"], Q) and isinstance(values["hull"], Q)
        for sign in (-1, 1):
            pieces = []
            for run in original["segments"]:
                # A 3-4-5 rotation, optional reflection, scale, translation and
                # reversal of one child of each unequal split.
                a, b = [(3*x - 4*y + 13, sign*(4*x + 3*y) - 7) for x, y in run["ends"]]
                mid = tuple(Q(2*u + v, 3) for u, v in zip(a, b, strict=True))
                pieces.extend([(a, mid), (b, mid)])
            assert measure(geometry(*reversed(pieces))) == values


def test_strict_interior_excludes_axis_ties_and_collinear_sets():
    origin = (0, 0)
    runs = [(origin, (2, 0)), (origin, (0, 2)), (origin, (1, 1))]
    # In this frame, the two axis-aligned runs supply no sign.
    assert not measure(geometry(*runs))["nominal_all_frames"]
    assert measure(geometry(*runs, (origin, (-1, 1))))["nominal_all_frames"]
    # Two perpendicular lines have antipodal doubled directions.
    assert measure(geometry(*runs[:2])) == dict(direction=Q(1, 2), hull=Q(1, 2),
                                               nominal_all_frames=False)
    assert measure(geometry((origin, (1, 0)), ((2, 0), (4, 0)))) == dict(
        direction=0, hull=0, nominal_all_frames=False)


def test_direction_and_envelope_measure_different_information():
    records, _ = cases()
    assert measure(records["E/G88-A-17"]["geometry"]) == dict(
        direction=Q(4808, 19199), hull=Q(2084, 8535), nominal_all_frames=False)
    i, j = [measure(records[r + "/V-17"]["geometry"]) for r in "IJ"]
    assert i["hull"] == j["hull"] == Q(15, 23)
    assert (i["direction"], j["direction"]) == (Q(270, 679), Q(435, 1088))
    parallel = geometry(((0, 0), (1, 0)), ((0, 1), (1, 1)))
    assert measure(parallel) == dict(direction=0, hull=1, nominal_all_frames=False)


def test_connectivity_is_not_inferred():
    original = cases()[0]["grid/G"]["geometry"]
    alternative = deepcopy(original)
    alternative["contacts"][0]["alternatives"] = ["junction"]
    assert measure(alternative) == measure(original)


@pytest.mark.parametrize("bad", [geometry(), geometry(((1, 2), (1, 2))),
                                 geometry(((1, 2), (float("nan"), 3)))])
def test_invalid_input(bad):
    with pytest.raises(ValueError):
        measure(bad)
