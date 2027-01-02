"""Exact examples and controls for corrected geometry without source images."""
from copy import deepcopy
from fractions import Fraction as Q
import json
import sys

import pytest

from tools.runic import scale_geometry as sg
from tools.runic.plot_scale import render


@pytest.fixture(scope="module")
def samples():
    return sg.cases()[0]


def test_tiwaz_exact_apex_and_radii(samples):
    e = samples["E/G88-A-17"]
    f = samples["F/G88-A-17"]
    assert e["geometry"] == f["geometry"]
    assert e["radii"]["s3"] == [4, 3] and f["radii"]["s3"] == [4, 4]
    result = sg.scale(e["geometry"], 2, (43, 22))
    assert [s["ends"] for s in result["segments"]] == [
        [[43, 22], [7, 340]], [[43, 22], [3, 76]], [[43, 22], [83, 64]]]
    assert result["contacts"][0]["point"] == [43, 22]
    assert list(sg.products(e["geometry"]))[3:] == [(1129, 0), (167, -960), (841, 0)]
    assert sg.normalize(result, sg.scaled_radii(e["radii"], 2)) == sg.normalize(e["geometry"], e["radii"])
    assert sg.normalize(result, sg.scaled_radii(f["radii"], 2)) != sg.normalize(e["geometry"], e["radii"])


def test_original_partial_segment_and_noninteger_coordinates(samples):
    case = samples["G88-A-11-C01@60"]
    assert case["radii"] == {}
    segment = sg.scale(case["geometry"], "1/2")["segments"][0]
    assert segment["ends"] == [[Q(29, 4), Q(37, 2)], [Q(19, 2), Q(119, 2)]]
    shape, _ = sg.normalize(case["geometry"], {})
    assert shape["segments"][0]["ends"] == [[0, 0], [Q(9, 164), 1]]


@pytest.mark.parametrize("factor", [0, -2, True, False, float("nan"), float("inf"), "1/0"])
def test_invalid_sizes_rejected(samples, factor):
    with pytest.raises(ValueError):
        sg.scale(samples["grid/F"]["geometry"], factor)


def test_equal_shape_does_not_force_connectivity(samples):
    original = samples["grid/G"]["geometry"]
    new = sg.scale(original, 3)
    assert new["contacts"][0]["alternatives"] == ["crossing", "junction"]
    new["contacts"][0]["alternatives"].remove("junction")
    assert sg.segment_key(new) == sg.segment_key(original)
    assert sg.normalize(new, {}) != sg.normalize(original, {})


def test_exact_comparison_ignores_order_and_detects_distortion(samples):
    original = samples["E/G88-A-17"]["geometry"]
    other = sg.scale(original, "7/3", (5, -1))
    other["segments"].reverse()
    for s in other["segments"]:
        s["ends"].reverse()
    assert sg.segment_key(original) == sg.segment_key(other)
    for s in other["segments"]:
        for p in s["ends"]:
            p[0] *= 2
    assert sg.segment_key(original) != sg.segment_key(other)
    # Different horizontal positions of the junction despite identical aspect ratio.
    a, b = (samples[r + "/V-17"]["geometry"] for r in "IJ")
    for g in a, b:
        normalized, _ = sg.normalize(g, {})
        assert max(p[0] for s in normalized["segments"] for p in s["ends"]) == Q(15, 23)
    assert sg.segment_key(a) != sg.segment_key(b)


def test_zero_length_rejected(samples):
    g = deepcopy(samples["grid/I"]["geometry"])
    g["segments"][0]["ends"][1] = g["segments"][0]["ends"][0]
    with pytest.raises(ValueError):
        sg.scale(g, 1)


def test_exact_export_cli(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["scale_geometry", "--case", "E/G88-A-17",
                                      "--factor", "1/2", "--origin", "43", "22"])
    sg.main()
    result = json.loads(capsys.readouterr().out)
    assert result["geometry"]["segments"][0]["ends"][1] == ["34", "203/2"]
    assert result["normalization_min"] == ["33", "22"]
    assert result["normalization_span"] == "159/2"
    assert result["endpoint_radii"]["s3"] == ["2", "3/2"]
    assert result["normalized_radii"]["s3"] == ["4/159", "1/53"]
    assert result["round_trip_error"] == 0
    assert result["b"] == ["43/2", "11"]


def test_replay():
    result = sg.audit(*sg.cases())
    assert result["totals"] == dict(records=61, segments=253, radii=482, gaps=36,
                                    contacts=138, passed=549, segment_pairs=8019)
    assert len(set(result["partial_dx_over_dy"].values())) == 6
    pairs = result["coordinate_comparisons"]
    assert pairs["partial_variants"]["pairs"] == 15 and not pairs["partial_variants"]["equal_segments"]
    assert pairs["position_17"]["pairs"] == 45
    assert pairs["position_17"]["equal_segments"] == [("E/G88-A-17", "F/G88-A-17")]
    assert json.loads(json.dumps(result, default=str)) == json.loads((sg.DATA / "scaling.json").read_bytes())
    assert render() == (sg.DATA / "scale.svg").read_text(encoding="utf-8")
