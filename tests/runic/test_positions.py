"""Check selection, quantifiers, exact replay and the interpretation of overlap."""
from fractions import Fraction as Q
from itertools import combinations, product
import json
import sys

import pytest

from tools.runic import plot_positions, positions
from tools.runic.scale_geometry import DATA, cases
from tools.runic.score_paths import SCORES
from tools.runic.shape_measures import measure


@pytest.fixture(scope="module")
def report():
    return positions.audit()


def test_selection_and_replay(report):
    assert json.dumps(report, default=str, indent=2) + "\n" == (DATA/"positions.json").read_text(encoding="utf-8")
    groups = {"06": "CD", "07": "ABCD", "09": "CD", "10": "D", "11": "AD", "17": "EF", "22": "E", "24": "E"}
    assert report["groups"] == {k: [f"{r}/G88-A-{k}" for r in readers] for k, readers in groups.items()}
    inputs = cases()[0]
    eligible = {k for k in inputs if "/G88-A-" in k}
    assert len(eligible) == 28
    assert len(report["records"]) == 15 and len(report["excluded"]) == 13
    assert set(report["records"]) | set(report["excluded"]) == eligible
    for key, reasons in report["excluded"].items():
        c = inputs[key]
        assert ("gap" in reasons) == bool(c["geometry"]["gaps"])
        assert ("uncertain" in reasons) == (c["status"] != "recorded")
    for key in report["records"]:
        assert inputs[key]["status"] == "recorded" and not inputs[key]["geometry"]["gaps"]
    assert list(report["between"]) == [a+"-"+b for a, b in combinations(groups, 2)]
    for pair, row in report["between"].items():
        a, b = pair.split("-")
        assert set(row["pairs"]) == {i+"/"+j for i, j in product(groups[a], groups[b])}


def test_saved_enclosures_and_totals(report):
    old = json.loads((DATA/"bounds.json").read_text(encoding="utf-8"))
    for key, row in report["records"].items():
        for name in SCORES:
            previous = old["records"][key][name]
            assert row[name]["baseline_outer"] == tuple(map(Q, previous["outer"]))
            assert row[name]["attained"] == tuple(map(Q, previous["attained"]))
            a, b = row[name]["outer"]
            x, y = row[name]["attained"]
            assert a <= x <= Q(previous["nominal"]) <= y <= b
    summary = report["summary"]
    assert summary["same_position_pairs"] == 10
    assert summary["reading_pairs"]["total"] == 95
    assert summary["reading_pairs"]["baseline_separated"] == 62
    assert summary["reading_pairs"]["collision"] == 5
    assert summary["position_pairs"] == dict(total=28, baseline_separated=16, separated=25, collision=3)
    assert summary["reading_pairs"]["separated"] == 84
    assert summary["reading_pairs"]["unresolved"] == 6
    assert {k for k, g in report["between"].items()
            if any(p["joint"] == "unresolved" for p in g["pairs"].values())} == {"07-09"}
    assert {k for k, g in report["between"].items() if g["joint"] == "collision"} == {"06-24", "07-09", "10-17"}
    assert summary["repeated_only"] == dict(total=10, baseline_separated=6, collision=1, separated=9)
    assert summary["excluding_11"]["total"] == 21 and summary["excluding_11"]["collision"] == 3


def test_common_placement_for_each_repeated_position(report):
    inputs = cases()[0]
    targets = positions.repeat_placements(inputs)
    assert len(targets) == 12
    for pos, keys in report["groups"].items():
        row = report["within"][pos]
        if len(keys) == 1:
            assert row == dict(pairs=0, joint="single reading")
            continue
        assert row["joint"] == "attainable"
        for key in keys:
            case, g = inputs[key], targets[key]
            assert measure(g).items() >= {(name, row[name]) for name in SCORES}
            for s, t in zip(case["geometry"]["segments"], g["segments"], strict=True):
                assert s["id"] == t["id"]
                for p, q, r in zip(s["ends"], t["ends"], case["radii"][s["id"]], strict=True):
                    assert sum((i-j)**2 for i, j in zip(p, q)) <= r*r


def test_union_of_readers_and_touching_intervals():
    def scores(x, y):
        return {name: dict(baseline_outer=r, outer=r, attained=r) for name, r in zip(SCORES, (x, y))}

    a, b = (0, 1), (2, 3)
    target = scores(a, a)
    separated = positions.reading_pair(target, scores(b, a))
    other = positions.reading_pair(target, scores(a, b))
    touch = positions.reading_pair(target, scores((1, 2), (1, 2)))
    assert touch["direction"] == touch["hull"] == "attainable"
    assert touch["joint"] == "unresolved"
    group = positions.group_pair(dict(x=separated, y=other))
    assert group["joint"] == "separated" and group["sufficient_alone"] == []
    assert positions.group_pair(dict(x=separated, y=touch))["joint"] == "unresolved"
    witness = positions.reading_pair(target, target, witness=True)
    assert positions.group_pair(dict(x=separated, y=touch, z=witness))["joint"] == "collision"
    with pytest.raises(ValueError, match="contradicts"):
        positions.reading_pair(target, scores(b, b), witness=True)
    with pytest.raises(ValueError, match="empty"):
        positions.group_pair({})


def test_reject_incompatible_inputs(report, monkeypatch, capsys):
    monkeypatch.setattr(positions, "cases", lambda: ({}, {}))
    with pytest.raises(ValueError, match="replay endpoint"):
        positions.audit()
    monkeypatch.setattr(positions, "audit", lambda: report)
    monkeypatch.setattr(sys, "argv", ["positions", "--pair", "10-17"])
    positions.main()
    assert json.loads(capsys.readouterr().out)["joint"] == "collision"
    monkeypatch.setattr(sys, "argv", ["positions", "--pair", "11-11"])
    with pytest.raises(SystemExit) as error:
        positions.main()
    assert error.value.code == 2


def test_saved_figure_recreates_score_pairs(report):
    svg = plot_positions.render(report)
    assert svg == (DATA/"positions.svg").read_text(encoding="utf-8")
    for w, left, right in plot_positions.drawings(report["witnesses"]):
        for lines in (left, right):
            actual = measure(dict(segments=[dict(ends=ends) for ends in lines]))
            for name in SCORES:
                assert abs(actual[name]-w[name]) < Q(1, 10**13)


def test_refuse_different_crops_across_packets(tmp_path, monkeypatch):
    inputs = cases()[0]
    for name in ("machine.json", "atlas.json"):
        raw = json.loads((DATA/name).read_bytes())
        if name == "machine.json":
            cases_a = raw.get("readers", raw)["A"]["cases"]
            next(c for c in cases_a if c["form_id"] == "G88-A-11")["sha256"] = "0"*64
        (tmp_path/name).write_text(json.dumps(raw), encoding="utf-8")
    monkeypatch.setattr(positions, "DATA", tmp_path)
    with pytest.raises(ValueError, match="different crops"):
        positions.repeat_placements(inputs)
