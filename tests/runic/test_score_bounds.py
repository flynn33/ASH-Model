"""Check the endpoint comparison, replayed witnesses and source partitions."""
from copy import deepcopy
from fractions import Fraction as Q
import json
import sys

import pytest

from tools.runic import plot_kylver_witness, score_bounds
from tools.runic.endpoint_model import sqrt_up, vertices
from tools.runic.scale_geometry import DATA, cases
from tools.runic.score_paths import SCORES, bend_06, fit_segments, placements
from tools.runic.shape_measures import measure


@pytest.fixture(scope="module")
def report():
    return score_bounds.audit()


def test_saved_audit_and_diagram(report):
    assert json.dumps(report, default=str, indent=2) + "\n" == (DATA/"bounds.json").read_text(encoding="utf-8")
    assert plot_kylver_witness.render().encode("utf-8") == (DATA/"kylver-witness.svg").read_bytes()
    assert len(report["records"]) == 52
    assert len(report["excluded_without_radii"]) == 9
    assert sum(r["placements"] for r in report["records"].values()) == 4344
    old = json.loads((DATA/"invariance.json").read_text(encoding="utf-8"))
    assert report["inputs_sha256"] == old["inputs_sha256"]
    for key, r in report["records"].items():
        for name in SCORES:
            assert r[name]["nominal"] == Q(old["records"][key][name])


def test_rational_root_rounds_up_even_beyond_float_precision():
    for unit in (Q(1, 17), 1, 100):
        for x in (0, 2, Q(1, 10**100), 1+Q(1, 10**100), 5**80):
            value = sqrt_up(x, unit)
            step = Q(unit, 2**20)
            assert value**2 >= x and (value == 0 or (value-step)**2 < x)
    assert sqrt_up(4, 1) == 2
    for x, unit in ((-1, 1), (1, 0), (2, -1)):
        with pytest.raises(ValueError):
            sqrt_up(x, unit)


def test_junction_identification_and_relaxation():
    records = cases()[0]
    case = deepcopy(records["K/VG207-R-17"])
    points, edges = vertices(case)
    assert [r for p, r in points if p == (86, 84)] == [6, 4, 4]
    assert [r for p, r in points if p == (83, 98)] == [4]
    assert len(edges) == 5
    # An interior annotation in C09 does not insert or snap endpoints.
    assert len(vertices(records["C/G88-A-09"])[0]) == 6
    case["geometry"]["contacts"][0]["segments"].append("missing")
    with pytest.raises(ValueError, match="contact"):
        vertices(case)
    for bad in ([-1, 1], [True, 1], [2], [2, 2, 2]):
        case = deepcopy(records["A/G88-A-11"])
        case["radii"]["s1"] = bad
        with pytest.raises(ValueError):
            vertices(case)


def test_boundary_rule_does_not_upgrade_outer_overlap():
    a = dict(outer=(0, 1), attained=(0, Q(1, 2)))
    b = dict(outer=(1, 2), attained=(1, 2))
    assert score_bounds.compare(a, b) == "unresolved"
    assert score_bounds.compare(dict(a, attained=(0, 1)), b) == "attainable"
    assert score_bounds.compare(a, dict(b, outer=(1+Q(1, 10**50), 2))) == "separated"
    # Equal projections do not imply the same pair occurs simultaneously.
    assert score_bounds.joint({0: (1, 1), 1: (0, 0)}, {0: (1, 0), 1: (0, 1)}) is None


def test_design_and_separation_counts(report):
    groups = report["comparisons"]
    assert {k: len(v) for k, v in groups.items()} == {
        "same_packet": 26, "second_view": 16, "objects_07": 16, "objects_17": 8,
        "objects_24": 8, "drawings_07": 4, "drawings_17": 4}
    packet = report["summary"]["same_packet"]
    assert packet["joint"] == dict(attainable=12, separated=1, unresolved=13)
    assert packet["direction"] == packet["hull"] == dict(attainable=21, separated=1, unresolved=4)
    assert len(report["recorded_gap_free_pairs"]) == 5
    for pair in report["recorded_gap_free_pairs"]:
        assert "G88-A" in pair and groups["same_packet"][pair]["joint"] == "attainable"
    assert groups["same_packet"]["G/VG207-R-17 | H/VG207-R-17"]["joint"] == "separated"
    assert report["summary"]["second_view"]["joint"] == dict(separated=3, unresolved=13)
    for group, n in (("objects_07", 4), ("objects_17", 6), ("objects_24", 0)):
        assert sum(row["joint"] == "separated" for row in groups[group].values()) == n
        for pair in groups[group]:
            a, b = pair.split(" | ")
            assert "/G88-A-" in a and "/VG207-R-" in b and a[-2:] == b[-2:] == group[-2:]
            assert report["records"][b]["status"] == "uncertain"
    for pair in groups["drawings_17"]:
        k, v = [report["records"][x]["hull"] for x in pair.split(" | ")]
        assert k["general_outer"][1] >= v["general_outer"][0]
        assert k["outer"][1] <= Q(2056, 5949) < Q(137, 324) <= v["outer"][0]


def test_every_joint_example_respects_support_and_retains_gaps(report):
    records = cases()[0]
    for pair, result in report["comparisons"]["same_packet"].items():
        if result["joint"] != "attainable":
            continue
        values = []
        for k, move in zip(pair.split(" | "), result["examples"], strict=True):
            case = records[k]
            g = score_bounds.example(k, str(move), records)
            values.append(measure(g))
            sites = {}
            for s, t in zip(case["geometry"]["segments"], g["segments"], strict=True):
                assert s["id"] == t["id"] and t["ends"][0] != t["ends"][1]
                for p, q, r in zip(s["ends"], t["ends"], case["radii"][s["id"]], strict=True):
                    assert sum((x-y)**2 for x, y in zip(p, q, strict=True)) <= r*r
                    assert sites.setdefault(tuple(p), q) == q
            for c, d in zip(case["geometry"]["contacts"], g["contacts"], strict=True):
                assert c == dict(d, point=c["point"])
                assert d["point"] == sites.get(tuple(c["point"]), c["point"])
            for old, new in zip(case["geometry"]["gaps"], g["gaps"], strict=True):
                assert old == dict(new, ends=old["ends"])
                assert [p is None for p in old["ends"]] == [p is None for p in new["ends"]]
        assert all(values[0][name] == values[1][name] for name in SCORES)


def test_bend_and_adverse_paths():
    records = cases()[0]
    for reader in "CD":
        key = reader + "/G88-A-06"
        case = deepcopy(records[key])
        result = measure(bend_06(key, case))
        assert (result["direction"], result["hull"]) == (Q(2026, 4271), Q(1013, 1985))
        case["radii"]["s1"][0] = 0
        with pytest.raises(ValueError, match="unsupported"):
            bend_06(key, case)
    assert fit_segments(records["E/G88-A-24"], records["F/G88-A-24"]) is None
    # Radius 2 can send the first site through the second. Even a nonzero
    # final run is inadmissible if linear interpolation would collapse it.
    case = dict(geometry=dict(segments=[dict(id="x", ends=[[0, 0], [1, 0]])],
                              contacts=[], gaps=[]), radii={"x": [2, 0]})
    for _, g in placements(case):
        assert g["segments"][0]["ends"][0][0] < 1


def test_case_replay_and_missing_support(monkeypatch, capsys, report):
    def run(*args):
        monkeypatch.setattr(sys, "argv", ["score_bounds", *args])
        score_bounds.main()
        return json.loads(capsys.readouterr().out)
    key = "I/K-17"
    assert Q(run("--case", key)["hull"]["outer"][1]) == report["records"][key]["hull"]["outer"][1]
    assert run("--case", "D/G88-A-06", "--move", "kylver06")["scores"]["direction"] == "2026/4271"
    for args in (("--case", "grid/G"), ("--move", "2"), ("--case", key, "--move", "999")):
        with pytest.raises(SystemExit, match="2"):
            run(*args)
