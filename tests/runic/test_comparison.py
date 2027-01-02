"""ARG-01 development checks for two inscriptions and a separate illustration analysis."""
from copy import deepcopy
from fractions import Fraction
import json
import math
import xml.etree.ElementTree as ET

import pytest

from tools.runic.arg01 import DATA
from tools.runic.compare_inscriptions import (
    arm_coordinates, check_pair, chord_angle, differences, evaluate_stems, full_frame, illustrations, photos, three_runs,
)
from tools.runic.plot_comparison import render


def register():
    return json.loads((DATA / "comparison.json").read_bytes())


def test_no_photo_pair_survives_and_no_gap_disappears():
    result = photos(register())
    assert result["07_change_deg"] == {a+b: None for a in "ABCD" for b in "GH"}
    assert result["17_distances"] == {a+b: None for a in "EF" for b in "GH"}
    assert result["17"][0]["E"]["positive"]["coordinates"] == ["517/2845", "898/8535"]
    assert result["17"][1] == {"excluded": "uncertain visibility or gap"}
    assert result["observations"] == {
        "G07": ["uncertain", 5, 1], "G12": ["uncertain", 4, 0],
        "G17": ["uncertain", 4, 2], "G24": ["uncertain", 4, 2],
        "H07": ["uncertain", 4, 1], "H12": ["uncertain", 4, 0],
        "H17": ["uncertain", 1, 0], "H24": ["uncertain", 4, 1],
    }
    matches = result["partial_landmarks"]
    assert [len(t) for t in matches.values()] == [5, 5, 2, 7]
    assert all(v["overlap"] for t in matches.values() for v in t.values())
    assert [max(v["distance_px"] for v in t.values()) for t in matches.values()] == [
        6.708204, 3.605551, 1, 2.828427]
    for name in ("grumpan.json", "illustrations.json"):
        records = json.loads((DATA / name).read_bytes())
        assert all(c["alternatives"] != ["crossing"] for x in records.values()
                   for case in x["cases"] for c in case["geometry"]["contacts"])


def test_no_promotion_or_change_of_inputs():
    for key, value in [("approved_forms", ["VG207-R-17"]), ("plan_sha256", "0"*64),
                       ("readers_sha256", "0"*64), ("registered_utc", "2099-01-01T00:00:00Z"),
                       ("outer_tips", {"G": ["s1:0"], "H": None})]:
        with pytest.raises(ValueError):
            photos(dict(register(), **{key: value}))
    reg = register()
    reg["candidate_image"]["family_id"] = "DIE-377"
    with pytest.raises(ValueError, match="wrong source"):
        photos(reg)
    reg = register()
    reg["candidates"][0]["rect_xyxy"][2] = 1795
    with pytest.raises(ValueError):
        photos(reg)


def test_outer_tips_and_illustration_bounds():
    result = illustrations()
    assert all(v is None for v in result["17_distances"].values())
    assert [round(v[0], 4) for v in result["07_change_deg"].values()] == [
        17.2426, 18.6057, 17.7237, 19.0869]
    assert min(v[1] for v in result["07_change_deg"].values()) == pytest.approx(3.9988294)
    for row in result["07_deg"]:
        for nominal, low, high in row.values():
            assert low < nominal < high
    # Independent cosine calculation for reader I on Kylver, using raw tip coordinates.
    a, b = (24, 74), (-22, 69)
    expected = math.degrees(math.acos((24*(-22)+74*69) / (math.hypot(*a)*math.hypot(*b))))
    assert result["07_deg"][0]["I"][0] == pytest.approx(expected)
    assert (DATA / "comparison.svg").read_bytes() == render().encode()
    ET.fromstring(render())


def test_similarity_and_conditional_bounds():
    v, w = (10, 70), (-20, 16)
    z, radius = arm_coordinates(v, w, 2, 3)
    assert z == (Fraction(920, 5000), Fraction(1560, 5000))
    rotated = lambda p: (-7*p[1], 7*p[0])
    z2, r2 = arm_coordinates(rotated(v), rotated(w), 14, 21)
    assert z2 == z and r2 == pytest.approx(radius)
    assert arm_coordinates((-10, 70), (20, 16), 2, 3)[0] == (z[0], -z[1])
    # Perturb both chords on their uncertainty circles, using complex division as a check.
    for i in range(24):
        for j in range(24):
            dz = (complex(*w) + 3*1j**(j/6)) / (complex(*v) + 2*1j**(i/6))
            assert abs(dz - complex(*z)) <= radius
    tips = [((1, 2), 1), ((12, 3), 2), ((11, 22), 2), ((3, 23), 1)]
    moved = [((13-9*y, 7+9*x), 9*r) for (x, y), r in tips]
    assert chord_angle(moved) == pytest.approx(chord_angle(tips))
    with pytest.raises(ValueError, match="cross internally"):
        chord_angle([tips[i] for i in [0, 2, 1, 3]])
    with pytest.raises(ValueError, match="distinct"):
        chord_angle(tips[:-1])
    with pytest.raises(ValueError, match="direction"):
        arm_coordinates(v, w, 100, 0)
    with pytest.raises(ValueError, match="side"):
        arm_coordinates(v, (5, 35), 0, 1)


def test_three_run_screen_accepts_only_explicit_common_junction():
    case = json.loads((DATA / "illustrations.json").read_bytes())["I"]["cases"][-1]
    assert case["form_id"] == "V-17"
    points = {f"{s['id']}:{i}": (tuple(p), support["radii_px"][i])
              for s, support in zip(case["geometry"]["segments"], case["support"], strict=True)
              for i, p in enumerate(s["ends"])}
    landmarks, _ = three_runs(case, points)
    check_pair(landmarks, landmarks)
    with pytest.raises(ValueError, match="disjoint"):
        check_pair(landmarks, dict(landmarks, foot=((37, 58), 1)))
    keys = [("I", "17"), ("J", "17")]
    data = evaluate_stems(dict.fromkeys(keys, case), dict.fromkeys(keys, points), "IJ", "17")
    assert differences(data, data, "I", "J")["IJ"]["positive"]["distance"] == 0
    for choices in (["crossing"], ["crossing", "junction"]):
        altered = deepcopy(case)
        altered["geometry"]["contacts"][0]["alternatives"] = choices
        with pytest.raises(ValueError, match="unresolved"):
            three_runs(altered, points)
    with pytest.raises(ValueError, match="longest"):
        three_runs(case, dict(points, **{"s3:1": ((17, 58), 27)}))
    with pytest.raises(ValueError, match="gap"):
        three_runs(dict(case, geometry=dict(case["geometry"], gaps=[{"status": "unknown"}])), points)


def test_reversible_exports_preserve_coverage():
    for reg, name, segments, gaps in [(register(), "grumpan.json", 30, 7),
                                      (json.loads((DATA / "plates.json").read_bytes()),
                                       "illustrations.json", 34, 4)]:
        export = full_frame(reg, name)
        assert len(export) == 8
        assert all(row["max_round_trip_error_px"] == 0 for row in export)
        assert all(row["inverse_offset_px"] == [-v for v in row["offset_px"]] for row in export)
        assert sum(len(row["record"]["geometry"]["segments"]) for row in export) == segments
        assert sum(len(row["record"]["geometry"]["gaps"]) for row in export) == gaps
