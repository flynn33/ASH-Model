"""Independent checks of the angular reconstruction and its witnesses."""
from copy import deepcopy
from fractions import Fraction as Q
from hashlib import sha256
from itertools import combinations
import json
from types import SimpleNamespace
from xml.etree import ElementTree

import pytest

from tools.runic.geometry import arg23, recover
from tools.runic.geometry.release import STUDIES, encode, release

BASE = STUDIES/"ARG-23"


def test_unscaled_and_inverted_triangle():
    graph = arg23.chain([(1, 2), (4, 3), (9, -11), (1, 2)])
    packet, key = recover.mask(graph)
    ds, result = recover.assess(packet, key)
    assert ds == [(1, 0), (1, -47), (-11, 47)]
    assert result["verdict"] == "determined"
    assert result["freedom"] == result["sufficient_prefix"] == 0
    assert len(arg23.invariance(graph, ds, result)) == 14
    corrupt = deepcopy(packet)
    for item in corrupt["angles"][0][1]:
        item[1] += 1
    with pytest.raises(ValueError, match="conflicting paths"):
        recover.propagate(corrupt)


def test_invalid_contacts_and_nonpositive_lengths():
    graph = arg23.chain([(0, 0), (1, 0), (1, 2), (0, 2), (0, 1)])
    packet, key = recover.mask(graph)
    ds, _ = recover.propagate(packet)
    for tip, reason in [((0, 0), "coincident"), ((0, -1), "undeclared"), ((0, 3), "nonpositive")]:
        with pytest.raises(ValueError, match=reason):
            recover.verify(packet, (*key[:-1], tip), ds, [])
    packet["free"] = [1]
    with pytest.raises(ValueError, match="unsupported crossing"):
        recover.verify(packet, key, ds, [])
    with pytest.raises(ValueError, match="inconsistent"):
        recover.solve([[1, 1], [1, -1]])
    with pytest.raises(ValueError, match="positive rational"):
        recover.positive_root(Q(2))
    with pytest.raises(ValueError, match="collapsed"):
        recover.mask(SimpleNamespace(runs=(((0, 0), (0, 0)),), free=set()))


def test_replay():
    for name, data in release(23, arg23.build).items():
        assert (BASE/name).read_bytes() == data.encode()
    ElementTree.parse(BASE/"counterexamples.svg")


def distances(points):
    def d(a, b):
        return sum((Q(x)-Q(y))**2 for x, y in zip(a, b, strict=True))
    raw = [d(a, b) for a, b in combinations(points, 2)]
    return [length/max(raw) for length in raw]


def test_packets_and_solutions():
    packets = json.loads((BASE/"angle-inputs.json").read_bytes())
    data = json.loads((BASE/"freedom.json").read_bytes())
    records = data["assignments"]
    assert len(records) == 24
    assert sum(row["verdict"] == "unresolved" for row in records.values()) == 7
    for digest, packet in packets.items():
        assert digest == sha256(encode(packet).encode()).hexdigest()
        assert set(packet) == {"runs", "free", "angles"}
    for row in [*records.values(), *data["controls"].values()]:
        if row["verdict"] == "unresolved":
            continue
        packet = packets[row["packet"]]
        assert len(row["transformations"]) == 14
        assert row["sufficient_prefix"] == len(row["ratios"])
        # These cases are trees or simple quadrilaterals after merging contacts geometrically.
        edges = recover.pieces(packet)
        if len(edges) == len(row["key"]):
            assert len(edges) == 4 and row["freedom"] == 1
        else:
            assert row["freedom"] == len(edges)-1 == len(row["key"])-2
        assert distances(row["solutions"][0]) == distances(row["key"])
        if row["verdict"] == "multiple":
            assert sorted(distances(row["solutions"][1])) != sorted(distances(row["key"]))
        else:
            assert row["verdict"] == "determined" and row["freedom"] == 0
        # Compare every pair of relative directions by cross-multiplying complex chords.
        def vectors(points):
            return [(Q(points[j][0])-Q(points[i][0]), Q(points[j][1])-Q(points[i][1]))
                    for i, j in edges]
        ref = vectors(row["key"])
        for sample in [*row["solutions"], *(r["alternative"] for r in row["ratios"] if r["freedom"])]:
            turns = [(a*x+b*y, a*y-b*x) for (a, b), (x, y) in zip(ref, vectors(sample), strict=True)]
            assert all(x or y for x, y in turns)
            for (a, b), (x, y) in combinations(turns, 2):
                assert a*y == b*x and a*x+b*y > 0
    assert data["probes"]["disconnected"]["rotations"] == 1
    assert "conflicting paths" in data["probes"]["contradiction"]["error"]


def test_shape_freedom_and_ratio_redundancy():
    rows = json.loads((BASE/"freedom.json").read_bytes())["assignments"]
    witnesses = arg23.placements(include_prefixes=True)
    assert witnesses.keys() == {name for name, row in rows.items() if row["verdict"] != "unresolved"}
    for name, graphs in witnesses.items():
        base = recover.mask(graphs[0])[0]
        assert all(recover.mask(g)[0] == base for g in graphs)
        record = rows[name]
        assert (record["verdict"] == "determined") == name.startswith(("A/G88-A-11:", "D/G88-A-11:"))
        ratios = record["ratios"]
        if name.split(":")[0].endswith("09"):
            assert [r["freedom"] for r in ratios] == [3, 2, 2, 1, 0]
            assert Q(ratios[1]["square"])/Q(ratios[0]["square"]) == Q(ratios[2]["square"])
        if name.split(":")[0].endswith("22"):
            assert ratios == [dict(pair=[0, 1], square="2501/4489", freedom=0)]
