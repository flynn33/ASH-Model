"""Independent role separation, strict transfer, inverse and composition controls."""
from collections import Counter

import pytest

from tools.runic import arg10
from tools.runic.arg03 import digest


def test_stage_1():
    training, applications = arg10.controls()
    p = arg10.forecast(training, applications)
    assert {key: row["reason"] for key, row in p["trials"].items() if row["reason"]} == {
        "reverse": "reversal", "shared": "shared identity", "copy": "dependent copy"}
    for key, value in (("family", "U"), ("source", "a"), ("answer", "000000000")):
        bad = [applications[0], dict(applications[1], **{key: value})]
        with pytest.raises(ValueError):
            arg10.forecast(training, bad)


def test_stage_2():
    training, applications = arg10.controls()
    assert arg10.operator(training["left"], training["right"]) == dict(
        status="translation", difference="101010100", message="0010")
    for target, reason in [(training["left"], "collision"), ("101100100", "forbidden")]:
        p = arg10.forecast(dict(training, right=target), applications)
        assert p["operator"]["status"] == reason and p["operator"]["message"] is None
        assert all(r["prediction"] is None for r in p["trials"].values())


def test_stage_3():
    training, applications = arg10.controls()
    result = arg10.forecast(training, applications)
    assert len(result["trials"]) == len(applications)
    for row in applications:
        w = result["trials"][row["trial"]]["prediction"]
        if w:
            assert w[7] == row["state"][7]
            assert int(w, 2) ^ 340 == int(row["state"], 2)
    assert arg10.composition() == dict(inverse=256*16, composition=256*16**2)


def test_stage_4():
    result = arg10.audit()["transfer"]
    assert (result["predicted"], result["state_hits"], result["unique_hits"]) == (3, 2, 1)
    assert Counter(v["status"] for v in result["trials"].values()) == {
        "unique": 1, "ambiguous": 1, "miss": 1, "abstain": 3}
    assert result["trials"]["first"]["candidates"] == ["b", "copy-b"]
    assert result["shuffled_hits"] == {"0": 1, "2": 1}


def test_stage_5():
    p = arg10.forecast(*arg10.controls())
    sealed = digest(p)
    with pytest.raises(ValueError, match="missing scheduled target"):
        arg10.score(p, sealed, {})
    p["trials"]["first"]["prediction"] = "000000000"
    with pytest.raises(ValueError, match="digest"):
        arg10.score(p, sealed, {})
    training, applications = arg10.controls()
    p = arg10.forecast(training, applications[3:])
    assert arg10.score(p, digest(p), {})["upper_tail"] is None
