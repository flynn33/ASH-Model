"""Check the complete orientation audit against the stored readings and figure."""
import json
import sys
from copy import deepcopy
from fractions import Fraction as Q

import pytest

from tools.runic import contact_graph, invariance, plot_invariance
from tools.runic.scale_geometry import DATA, cases
from tools.runic.sensitivity import endpoints
from tools.runic.shape_measures import measure


@pytest.fixture(scope="module")
def records():
    return cases()[0]


def test_audit_and_figure_replay():
    report = invariance.audit()
    assert json.dumps(report, default=str, indent=2) + "\n" == (DATA / "invariance.json").read_text()
    assert plot_invariance.render() == (DATA / "invariance.svg").read_text(encoding="utf-8")
    summary = report["summary"]
    assert summary["orientation_replays"] == 488
    assert summary["nominal_all_frames"] == 24
    assert len(report["same_packet_pairs"]) == 26
    assert summary["exact_pair_matches"] == {
        "direction": ["EF/G88-A-17"], "hull": ["EF/G88-A-17", "IJ/V-17"]}
    rows = report["records"]
    assert len(rows) == 61
    readings = [r for r in rows.values() if "all_frames" in r]
    assert len(readings) == 52
    assert sum(len(r["all_frames"]) > 1 for r in readings) == 47
    clear = [r for r in readings if r["status"] == "recorded" and not r["gaps"]]
    assert len(clear) == 16 and all(r["all_frames"] != ["yes"] for r in clear)
    assert all("split_2" not in r and "original" not in r for r in rows.values() if r not in readings)


def test_three_line_counterexample(records):
    case = records["C/G88-A-09"]
    g = case["geometry"]
    assert list(invariance.triples(case)) == [(15, 153, 6), (20, 145, 6), (44, 27, 8)]
    assert endpoints(case)["both_slants"] is False
    for mirror, signs in [(False, ["positive", "positive", "negative"]),
                          (True, ["negative", "negative", "positive"])]:
        moved = invariance.reframe(g, (3, 4, 5), mirror)
        frame_case = dict(case, geometry=moved)
        y = -1 if mirror else 1
        assert [(5*a, 5*b) for a, b, _ in invariance.triples(frame_case)] == [
            (657, y*399), (640, y*355), (240, -y*95)]
        result = endpoints(frame_case)
        assert result["both_slants"] is True
        assert [s["slant"] for s in result["segments"].values()] == signs
        assert moved["contacts"][0]["point"] == [Q(406, 5), Q(y*242, 5)]
        assert contact_graph.analyze(moved)["counts"] == [1, 2, 3]
    assert measure(g) == dict(direction=Q(13052, 68985), hull=Q(6127, 13445),
                              nominal_all_frames=False)


def test_round_trip_with_open_gap_and_contact_alternatives(records):
    for key in ("B/G88-A-11", "C/G88-A-09"):
        g = records[key]["geometry"]
        original = deepcopy(g)
        moved = invariance.reframe(g, (8, 15, 17))
        assert invariance.reframe(moved, (8, -15, 17)) == original
        if key.startswith("B"):
            assert moved["gaps"][0]["ends"] == [[Q(652, 17), Q(78, 17)], None]
        numeric, graph = invariance.split_projections(moved, 5)
        assert len(numeric["segments"]) == 5*len(g["segments"])
        assert measure(numeric) == measure(original)
        assert contact_graph.analyze(graph) == contact_graph.analyze(original)
        assert g == original


def test_permitted_junction_movement_changes_both_scores(records):
    for reader in "EF":
        case = deepcopy(records[reader + "/G88-A-17"])
        g = case["geometry"]
        assert g["contacts"][0]["point"] == [43, 22]
        g["contacts"][0]["point"] = [39, 22]
        for run in g["segments"]:
            assert run["ends"][0] == [43, 22] and case["radii"][run["id"]][0] >= 4
            run["ends"][0] = [39, 22]
        assert measure(g) == dict(direction=Q(968, 3827), hull=Q(6276, 25477),
                                  nominal_all_frames=False)


def test_reject_invalid_transform_and_case(records, monkeypatch, capsys):
    g = records["grid/F"]["geometry"]
    for frame in ((1, 1, 1), (0, 0, 0), (1, 0, True)):
        with pytest.raises(ValueError, match="orthogonal"):
            invariance.reframe(g, frame)
    with pytest.raises(ValueError, match="equal parts"):
        invariance.split_projections(g, 0)
    monkeypatch.setattr(sys, "argv", ["invariance", "--case", "C/G88-A-09"])
    invariance.main()
    assert json.loads(capsys.readouterr().out)["example_frame"] == "yes"
    monkeypatch.setattr(sys, "argv", ["invariance", "--case", "missing"])
    with pytest.raises(SystemExit, match="2"):
        invariance.main()
