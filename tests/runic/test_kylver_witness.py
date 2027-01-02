"""Check a simultaneous, exact pair of scores without deciding the center contact."""
from copy import deepcopy
from fractions import Fraction as Q

import pytest

from tools.runic.kylver_witness import witness
from tools.runic.scale_geometry import cases
from tools.runic.shape_measures import measure


def test_joint_witness_preserves_each_record():
    records, _ = cases()
    snapshot = deepcopy(records)
    placed = witness(records)
    assert records == snapshot
    assert set(placed) == {r + "/G88-A-07" for r in "ABCD"}
    assert placed["A/G88-A-07"] == records["A/G88-A-07"]["geometry"]
    for key, g in placed.items():
        source = records[key]["geometry"]
        assert g["gaps"] == source["gaps"] == []
        scores = measure(g)
        assert (scores["direction"], scores["hull"]) == (Q(41484, 153049), Q(18886, 32609))
        ends = {}
        for old, new in zip(source["segments"], g["segments"], strict=True):
            assert old["id"] == new["id"]
            ends[new["id"]] = new["ends"]
            limits = records[key]["radii"][new["id"]]
            for (x, y), (u, v), r in zip(old["ends"], new["ends"], limits, strict=True):
                assert (x-u)**2 + (y-v)**2 <= r*r
        for old, new in zip(source["contacts"], g["contacts"], strict=True):
            assert old == dict(new, point=old["point"])
            assert all(new["point"] in ends[s] for s in new["segments"])
        center = next(c for c in g["contacts"] if c["point"] == [35, 115])
        assert set(center["alternatives"]) == {"crossing", "junction"}
    assert placed["B/G88-A-07"]["segments"][2]["ends"][1] == [63, Q(251, 5)]
    assert placed["C/G88-A-07"]["segments"][2]["ends"][1] == [Q(175, 3), 61]
    placed["A/G88-A-07"]["contacts"][0]["alternatives"].clear()
    assert records == snapshot


def test_all_incident_limits_apply():
    records, _ = cases()
    # Only the last occurrence of B's central endpoint disallows the move.
    records["B/G88-A-07"]["radii"]["s5"][0] = 1
    with pytest.raises(ValueError, match="outside its disk"):
        witness(records)


def test_reject_unmatched_contacts_and_gaps():
    records, _ = cases()
    g = records["C/G88-A-07"]["geometry"]
    g["gaps"].append({"status": "unknown"})
    with pytest.raises(ValueError, match="gap-free"):
        witness(records)
    g["gaps"].clear()
    g["contacts"][0]["segments"].pop()
    with pytest.raises(ValueError, match="incidence"):
        witness(records)
