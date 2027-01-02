"""Check the Tiwaz perturbations independently of the whole-disk guarantees."""
from copy import deepcopy
import json

import pytest

from tools.runic.scale_geometry import cases
from tools.runic.tiwaz_sensitivity import analyze


@pytest.fixture(scope="module")
def records():
    return cases()[0]


@pytest.mark.parametrize("label,upper,error", [("E", 36, 1343), ("F", 37, 1510)])
def test_witnesses_and_bounds(records, label, upper, error):
    case = records[label + "/G88-A-17"]
    original = deepcopy(case)
    result = analyze(case)
    assert case == original and json.loads(json.dumps(result)) == result
    assert result["fixed_tips"] == {s["id"]: s["ends"][1] for s in case["geometry"]["segments"]}
    assert result["scenarios"] == {
        "recorded": dict(apex=[43, 22], left_squared=1129, right_squared=841, arm_dot=167),
        "left_shift": dict(apex=[39, 22], left_squared=985, right_squared=1017, arm_dot=183),
        "down_shift": dict(apex=[43, 26], left_squared=929, right_squared=689, arm_dot=-9),
    }
    assert result["certificates"] == dict(
        stem_min_length=154, stem_longest=True, opposite_sides=True, forward_projections=True,
        left=dict(length_upper=41, error_upper=1373, dot=4653, det=2694),
        right=dict(length_upper=upper, error_upper=error, dot=2979, det=-3558))


def test_each_apex_disk_must_admit_the_same_displacement(records):
    original = records["E/G88-A-17"]
    for key in original["radii"]:
        case = deepcopy(original)
        segment = next(s for s in case["geometry"]["segments"] if s["id"] == key)
        segment["ends"].reverse()
        case["radii"][key].reverse()
        assert analyze(case) == analyze(original)
        case["radii"][key][1] = 3
        with pytest.raises(ValueError, match="incident disk"):
            analyze(case)


def test_larger_uncertainty_can_remove_guarantees(records):
    case = deepcopy(records["E/G88-A-17"])
    case["radii"]["s1"][1] = 150
    bounds = analyze(case)["certificates"]
    assert not any(bounds[k] for k in ("stem_longest", "opposite_sides", "forward_projections"))


def test_do_not_apply_witnesses_to_other_forms_or_ambiguous_contacts(records):
    for key, case in records.items():
        if key not in {"E/G88-A-17", "F/G88-A-17"}:
            with pytest.raises(ValueError):
                analyze(case)
    case = deepcopy(records["F/G88-A-17"])
    case["geometry"]["contacts"][0]["alternatives"].append("crossing")
    with pytest.raises(ValueError, match="junction"):
        analyze(case)


def test_junction_boundaries_and_joint_change(records):
    from fractions import Fraction

    for label in "EF":
        case = records[label + "/G88-A-17"]
        result = analyze(case)
        lim = result["fixed_tip_boundaries"]
        x, y = map(Fraction, lim["equal_arms_shift"])
        assert (x+20)**2 + (y-27)**2 == (x-20)**2 + (y-21)**2
        assert 3*x + 20*y == 0  # orthogonal to the equal-length line
        assert x*x + y*y == Fraction(lim["equal_arms_distance_squared"]) == Fraction(5184, 409)
        assert lim["right_angle_center"] == [43, 46]
        assert lim["distance_to_center"] == 24 and lim["right_angle_radius_squared"] == 409
        x, y = lim["simultaneous_limit_shift"]
        assert x*x+y*y == lim["simultaneous_limit_squared"] == 25
        assert 20*x-3*y == -72 and x*x+(y-24)**2 == 409
        # The negatives of the two outward normals span the direction to the nearest point.
        assert (409*x, 409*y) == (-72*20+71*3, 72*3+71*20)
        move = result["moving_tips"]
        assert move["left_squared"] == 808 and move["right_squared"] == 853
        assert move["arm_dot"] == -18
        for s in case["geometry"]["segments"]:
            new_ends = [move["apex"], move["tips"][s["id"]]]
            for (u, v), (x, y), r in zip(s["ends"], new_ends, case["radii"][s["id"]], strict=True):
                assert (u-x)**2+(v-y)**2 < r*r
    case = deepcopy(records["E/G88-A-17"])
    case["radii"]["s2"][1] = 1
    with pytest.raises(ValueError, match="tip displacement"):
        analyze(case)
