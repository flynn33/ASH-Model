"""Check the separate Grumpan exposure against the original comparison rules."""
from collections import Counter
from itertools import product
import json
import math

import pytest

from tools.runic.arg01 import DATA
from tools.runic.second_view import corner, full_frame, replay


def register():
    return json.loads((DATA / "second-view.json").read_bytes())


def test_replay_preserves_unresolved_contacts_and_every_exclusion():
    reg = register()
    result = replay(reg)
    assert result["07_deg"] == {"K": None, "L": None}
    assert result["17"] == {"excluded": "uncertain visibility or gap"}
    for source, tips, stems in [("vs_kylver", "ABCD", "EF"), ("vs_bruxe", "GH", "GH")]:
        for name, first in [("07_change_deg", tips), ("17_distances", stems)]:
            assert result[source][name] == {a+b: None for a, b in product(first, "KL")}
    exported = full_frame(reg, "lundberg.json")
    assert len(exported) == 8
    assert all(x["max_round_trip_error_px"] == 0 for x in exported)
    geometries = [x["record"]["geometry"] for x in exported]
    assert sum(len(g["segments"]) for g in geometries) == 34
    gaps = [gap for g in geometries for gap in g["gaps"]]
    assert len(gaps) == 13 and all(gap["status"] == "unknown" for gap in gaps)
    assert Counter(tuple(c["alternatives"]) for g in geometries for c in g["contacts"]) == {
        ("junction",): 7, ("crossing", "junction"): 6}
    assert all(x["record"]["status"] == "uncertain" for x in exported)


def test_disjoint_extents_and_unpaired_positions_are_retained():
    observations = replay(register())["observations"]
    assert [len(o["matched"]) for o in observations.values()] == [4, 6, 5, 6]
    disjoint = {(f, n): (v["distance_px"], v["sum_radii_px"])
                for f, o in observations.items() for n, v in o["matched"].items() if not v["overlap"]}
    assert disjoint == {("12", "upper diagonal start"): (35.846897, 10),
                        ("12", "upper diagonal end"): (15.297059, 12),
                        ("17", "diagonal end"): (26.907248, 11),
                        ("24", "left end"): (22.472205, 13)}
    assert observations["24"]["L"]["unpaired_xy"] == [(66, 86)]
    assert observations["07"]["K"]["unpaired_xy"] == [(54, 52)]
    assert sum(len(o[k]["unpaired_xy"]) for o in observations.values() for k in "KL") == 13


def test_local_turn_by_cosine_rule_and_interval_subtraction():
    result = replay(register())["exploratory_turn_24"]
    sides = {"G": ((44, 54), (59, 59), (84, 36)), "H": ((45, 54), (60, 59), (82, 38)),
             "K": ((36, 56), (73, 77), (99, 54)), "L": ((55, 68), (71, 73), (96, 52))}
    for label, (a, b, c) in sides.items():
        x, y, z = math.dist(a, b), math.dist(b, c), math.dist(a, c)
        expected = math.degrees(math.acos((x*x + y*y - z*z) / (2*x*y)))
        assert result["angle_deg"][label][0] == pytest.approx(expected, abs=1e-10)
    for i, j in product("GH", "KL"):
        a, l1, h1 = result["angle_deg"][i]
        b, l2, h2 = result["angle_deg"][j]
        assert result["change_deg"][i+j] == [b-a, l2-h1, h2-l1]
        assert l2-h1 < 0 < h2-l1


def test_turn_transforms_preserve_the_radii_and_require_incidence():
    def measured(scale, separated=False):
        a, b, c = [(15-scale*y, 5+scale*x) for x, y in [(2, 5), (11, 20), (20, 3)]]
        d = (b[0]+1, b[1]) if separated else b
        points = {"a:0": (a, scale), "a:1": (b, scale), "b:0": (d, 2*scale), "b:1": (c, scale)}
        case = {"geometry": {"segments": [{"id": "a", "ends": [list(a), list(b)]},
                                          {"id": "b", "ends": [list(d), list(c)]}]}}
        return corner(points, case, ("a:0", "a:1", "b:1"))
    assert measured(1) == pytest.approx(measured(100))
    with pytest.raises(ValueError, match="share"):
        measured(1, separated=True)


def test_rejects_substitution_promotion_and_changed_evidence():
    for key, value in [("approved_forms", ["VG207-R-07"]), ("readers_sha256", "0"*64),
                       ("first_registry_sha256", "0"*64), ("plan_sha256", "0"*64),
                       ("outer_tips", {"K": ["s1:0"], "L": None}),
                       ("analysis_utc", "2100-01-01T00:00:00Z")]:
        with pytest.raises(ValueError):
            replay(dict(register(), **{key: value}))
    reg = register()
    reg["placement"]["07"]["Lundberg"] = [1880, 1585]
    with pytest.raises(ValueError, match="outside"):
        replay(reg)
    first = json.loads((DATA / "comparison.json").read_bytes())["candidate_image"]
    for key, value in [("family_id", "DIE-377"), ("raster_rgb_sha256", first["raster_rgb_sha256"])]:
        reg = register()
        reg["candidate_image"][key] = value
        with pytest.raises(ValueError, match="family, duplicate"):
            replay(reg)
    reg = register()
    reg["landmarks"]["07"]["repeat"] = reg["landmarks"]["07"]["upper tip"]
    with pytest.raises(ValueError, match="twice"):
        replay(reg)
