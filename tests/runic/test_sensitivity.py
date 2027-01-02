"""Independent boundary fixtures and end-to-end ARG-01 sensitivity replay."""
from copy import deepcopy
from fractions import Fraction as Q
import json
import sys

import pytest

from tools.runic import sensitivity as study
from tools.runic.plot_sensitivity import render
from tools.runic.scale_geometry import DATA, FACTORS, cases, scale, scaled_radii


@pytest.fixture(scope="module")
def measured():
    return {k: v for k, v in cases()[0].items() if v["radii"]}


def test_ties_and_missing_support(measured):
    for delta, radii in [([1, 1], [0, 0]), ([3, 4], [2, 3]), ([2, 5], [1, 1])]:
        run = study.segment([[0, 0], delta], radii)
        if delta == [1, 1]:
            assert run["axis"] is None
        else:
            assert run["slant"] is None
        if delta == [3, 4]:
            assert not run["nonzero"]
    tied = study.segment([[0, 0], [5, 0]], [1, 1])
    shorter = study.segment([[0, 0], [2, 0]], [1, 0])
    assert not study.longer(tied, shorter)
    assert study.longer(dict(tied, length_squared=Q(2501, 100)), shorter)
    for bad in ([-1, 2], [1], []):
        with pytest.raises(ValueError):
            study.segment([[0, 0], [1, 2]], bad)
    with pytest.raises(ValueError):
        study.endpoints(dict(measured["E/G88-A-17"], radii={}))
    assert study.compare(None, None) == "unresolved"
    assert study.span_bounds([(0, 3), (1, 4)]) == (0, 8)


def test_all_scales_and_origins_preserve_decisions(measured):
    original = deepcopy(measured)
    assert len(measured) == 52
    for case in measured.values():
        before = study.endpoints(case)
        for factor in FACTORS:
            new = dict(case, geometry=scale(case["geometry"], factor, (-3, 7)),
                       radii=scaled_radii(case["radii"], factor))
            after = study.endpoints(new)
            for k in ("aspect", "longest", "has_wide", "both_slants"):
                assert before[k] == after[k]
            for k, bounds in before["span_bounds"].items():
                assert after["span_bounds"][k] == tuple(x*factor for x in bounds)
            for sid, run in before["segments"].items():
                assert after["segments"][sid] == dict(
                    run, length_squared=run["length_squared"]*factor**2,
                    radius_sum=run["radius_sum"]*factor)
    assert original == measured


def test_slants_ignore_order_and_reflection_but_depend_on_frame(measured):
    for case in measured.values():
        other = deepcopy(case)
        for s in other["geometry"]["segments"]:
            s["ends"] = [[-x, y] for x, y in reversed(s["ends"])]
            other["radii"][s["id"]].reverse()
        assert study.endpoints(other)["both_slants"] == study.endpoints(case)["both_slants"]
    # The same 3-4-5 rotation sends the two slants to the same quadrant.
    for v, w in [([4, 1], [8, 19]), ([4, -1], [16, 13])]:
        assert w == [3*v[0] - 4*v[1], 4*v[0] + 3*v[1]]
        assert study.segment([[0, 0], w], [0, 0])["slant"] == "positive"
        assert study.segment([[0, 0], v], [0, 0])["slant"] == ("positive" if v[1] > 0 else "negative")


def test_no_graph_decision_from_unchanged_coordinates(measured):
    case = measured["C/G88-A-09"]
    original = study.endpoints(case)
    other = deepcopy(case)
    for contact in other["geometry"]["contacts"]:
        contact["alternatives"] = ["junction"]
    assert study.endpoints(other) == original
    assert study.contact_graph.analyze(case["geometry"])["counts"] == [1, 2, 3]
    assert study.contact_graph.analyze(other["geometry"])["counts"] == [1]


def test_all_records_and_pairs(measured):
    result = study.audit()
    summary = result["summary"]
    assert set(result["readings"]) == set(measured)
    assert result["segment_summary"]["axis"] == {"wide": 15, "tall": 119, "unresolved": 107}
    assert result["segment_summary"]["slant"] == {"positive": 81, "negative": 79, "unresolved": 81}
    assert summary["readings"]["both_slants"] == {"true": 33, "false": 7, "unresolved": 12}
    assert summary["strict_longest"] == 25
    assert summary["agreed_slants"] == {"true": 16, "false": 2}
    assert len(result["pairs"]) == 26
    for feature, expected in {
        "aspect": (21, 0, 5), "both_slants": (18, 0, 8), "has_wide": (6, 1, 19),
        "segment_count": (11, 15, 0), "component_count": (10, 2, 14), "connected": (16, 1, 9)
    }.items():
        assert tuple(summary["paired"][feature][k] for k in ("same", "different", "unresolved")) == expected
    assert summary["paired_recorded_without_gaps"]["both_slants"] == {"same": 5}
    assert result["pairs"]["KL/VG207-R-07"]["has_wide"] == "different"
    assert result["pairs"]["KL/VG207-R-07"]["recorded_without_gaps"] is False
    assert len(result["partials_without_radii"]) == 6
    assert all(row["tall"] and row["positive"] for row in result["partials_without_radii"].values())
    assert len(result["grid_controls"]) == 3
    assert json.loads(json.dumps(result, default=str)) == json.loads((DATA / "sensitivity.json").read_bytes())
    assert render().encode("utf-8") == (DATA / "sensitivity.svg").read_bytes()
    with pytest.raises(ValueError, match="unmatched"):
        study.pair_results({k: v for k, v in result["readings"].items() if k != "E/G88-A-17"})


def test_detail_export(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["sensitivity", "--case", "K/VG207-R-07"])
    study.main()
    row = json.loads(capsys.readouterr().out)
    assert row["bounds"]["segments"]["s3"]["axis"] == "wide"
    assert row["status"] == "uncertain" and row["gaps"] == 1
