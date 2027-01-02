"""Independent checks of the registered families, vertex roles and placement limits."""
import csv
from copy import deepcopy
from fractions import Fraction as Q
from itertools import pairwise
import json

import pytest

from tools.runic import arg15, arg15_kylver as stone
from tools.runic.junction_order import Drawing, Run, compare, reduce_runs
from tools.runic.scale_geometry import cases


@pytest.fixture(scope="module")
def rebuilt():
    return arg15.outputs()


def test_release_and_controls(rebuilt):
    for name, raw in rebuilt.items():
        assert (arg15.BASE/name).read_bytes() == raw
    rows = list(csv.DictReader(rebuilt["comparisons.csv"].decode().splitlines()))
    assert len(rows) == 2002 + 105
    assert len({(r["left"], r["right"]) for r in rows}) == len(rows)
    # Reference answers from family symmetries, independent of graph search.
    for row in rows:
        x, y = row["left"], row["right"]
        actual = tuple(bool(int(row[k])) for k in arg15.STAGES)
        if row["family"] == "squares":
            a, b = [tuple(map(int, k[5:])) for k in (x, y)]
            equal = a == tuple(8-j for j in b[::-1])
            f, g = ([min(i, 8-i) for i in v] for v in (a, b))
            same = len(a) == len(b)
            expected = (same, same, f == g or f == g[::-1], equal, equal)
        elif row["family"] == "digits":
            pair = x[-1]+y[-1]
            expected = (pair in ("23", "25", "35", "69"),) + (pair in ("25", "69"),)*4
        elif row["family"] == "crossing":
            expected = (True, False, False, False, False)
        elif row["family"] == "steps":
            expected = (True,)*4 + (x[-1]+y[-1] == "13",)
        else:
            assert row["family"] in ("between", "repeat")
            expected = (x[-2:] == y[-2:],)*5
        assert actual == expected, (x, y)


def test_all_junction_witnesses(rebuilt):
    data = json.loads(rebuilt["witnesses.json"])
    raw = cases()[0]
    groups = {}
    for key, record in data["readings"].items():
        g = record["placement"]
        actual = {s["id"]: [tuple(map(Q, p)) for p in s["ends"]] for s in g["segments"]}
        for old in raw[key]["geometry"]["segments"]:
            name = old["id"]
            for p, q, r in zip(old["ends"], actual[name], raw[key]["radii"][name], strict=True):
                assert sum((x-y)**2 for x, y in zip(p, q)) <= r*r
        for c in g["contacts"]:
            x, y = map(Q, c["point"])
            for name in c["segments"]:
                (a, b), (u, v) = actual[name]
                assert (x-a)*(v-b) == (y-b)*(u-a)
                assert (x-a)*(x-u)+(y-b)*(y-v) <= 0
        groups.setdefault(key[-2:], []).append(actual)
    # Directly overlay every reading after removing the four exact extra points.
    for pos, forms in groups.items():
        signatures = []
        for form in forms:
            edges = list(form.values())
            if pos == "06" and len(edges) == 4:
                edges = [(edges[0][0], edges[1][1]), (edges[2][0], edges[3][1])]
            if pos == "07" and len(edges) == 5:
                edges[2:4] = [(edges[2][0], edges[3][1])]
            signatures.append(sorted(sorted(edge) for edge in edges))
        assert all(v == signatures[0] for v in signatures)
    assert data["summary"]["simultaneous"] == ["06", "07", "09", "11", "17"]
    assert data["summary"]["assignments"] == {"constructed": 17, "unresolved crossing continuation": 7}
    assert len(data["readings"]["C/G88-A-09"]["alternatives"]) == 4
    rows = list(csv.DictReader(rebuilt["runs.csv"].decode().splitlines()))
    rows = [r for r in rows if r["drawing"] == "D/G88-A-09"]
    assert [json.loads(r["ordered"]) for r in rows] == [["31/76"], ["82/145"], []]


def test_exact_similarity_and_subdivision():
    for drawings in arg15.controls().values():
        for original in drawings.values():
            def transform(p):
                x, y = p
                return (3*x-4*y+8, -4*x-3*y-13)
            mirrored = Drawing(tuple(Run(tuple(map(transform, run.points[::-1])), run.sources)
                                     for run in reversed(original.runs)))
            assert all(compare(original, mirrored))
    # Subdivide each free diagonal at exactly the same point. The runs carry
    # separate provenance, so reduce them separately before assembling the X.
    diagonal = arg15.controls()["crossing"]["free"]
    reduced = []
    for run in diagonal.runs:
        a, b = run.points
        parts = [Run(e, run.sources) for e in pairwise([a, (2, 2), b])]
        reduced.extend(reduce_runs(parts).runs)
    assert all(compare(diagonal, Drawing(tuple(reduced))))
    side = [Run(((0, 0), (0, 1)), ("a",)), Run(((0, 1), (0, 2), (0, 4)), ("b",)),
            Run(((0, 2), (2, 2)), ("c",))]
    assert reduce_runs(side).runs[0].positions == (Q(1, 2),)


def test_invalid_witnesses(monkeypatch):
    with pytest.raises(ValueError, match="empty"):
        reduce_runs([])
    for mid in ((0, 1), (1, 3), (1, 5), (1, 0)):
        with pytest.raises(ValueError):
            Run(((1, 0), mid, (1, 3)), ("s",))
    readings = cases()[0]
    key = "C/G88-A-09"
    case = readings[key]
    with pytest.raises(ValueError, match="collinear"):
        stone.validate(case, case["geometry"])
    g = stone.placements(readings)[key]
    bad = deepcopy(g)
    bad["contacts"][0]["alternatives"] = ["junction"]
    with pytest.raises(ValueError, match="changed contact"):
        stone.validate(case, bad)
    g["segments"][0]["ends"][0][0] += 100
    with pytest.raises(ValueError, match="unsupported endpoint"):
        stone.validate(case, g)
    monkeypatch.setattr(arg15, "PIN", "corrupt")
    with pytest.raises(ValueError, match="protocol"):
        arg15.check_inputs()


def test_unregistered_contacts_cannot_enter_a_witness():
    records = cases()[0]
    key = "D/G88-A-10"
    g = stone.placements(records)[key]
    case = deepcopy(records[key])
    case["geometry"]["contacts"].clear()
    g["contacts"].clear()
    with pytest.raises(ValueError, match="unrecorded intersection"):
        stone.validate(case, g)


def test_release_manifest_and_geometry_figure(tmp_path):
    from tools.runic import followup, plot_arg15

    followup.verify()
    altered = json.loads(followup.MANIFEST.read_bytes())
    altered["sha256"].pop("tools/runic/arg15.py")
    saved = tmp_path/"manifest.json"
    saved.write_text(json.dumps(altered), encoding="utf-8")
    with pytest.raises(ValueError, match="manifest"):
        followup.verify(saved)
    assert (arg15.BASE/"contacts.svg").read_bytes() == plot_arg15.render().encode()
