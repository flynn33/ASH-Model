"""Invented annotations and whole-identity shuffles within exchangeable strata."""
from collections import Counter
from itertools import permutations, product

import pytest

from tools.runic import arg11


def test_stage_1():
    fixture = arg11.controls()
    with pytest.raises(ValueError, match="distinct readers"):
        arg11.lock(dict(fixture, readers=["A", "A"]))
    with pytest.raises(ValueError, match="unexpected label input"):
        arg11.lock(dict(fixture, states={}))
    fixture["relations"][0]["labels"][0] = "unregistered"
    with pytest.raises(ValueError, match="unknown category"):
        arg11.lock(fixture)


def test_stage_2():
    result = arg11.audit()
    assert result["agreement"] == dict(paired=7, abstentions=1, raw="6/7", chance="26/49", kappa="16/23")
    assert result["undefined"] == dict(paired=1, abstentions=0, raw="1", chance="1", kappa=None)
    assert arg11.agreement([(None, "red")])["raw"] is None
    assert arg11.agreement([("a", "b"), ("b", "a")])["kappa"] == "-1"


def test_stage_3():
    report = arg11.audit()["consensus"]
    red = report["red"]
    assert (red["S"], red["N"], red["rate"]) == (1, 3, "1/3")
    assert Counter(p["reason"] for p in red["excluded"]) == {"shared identity": 2, "shared provenance": 1}
    assert red["rejected_operators"] == ["2", "3"]
    assert report["blue"]["rate"] == "0" and report["green"]["rate"] is None
    assert arg11._category(arg11.controls()["relations"][:1], {"a": 0, "b": 340}, {})["rate"] is None


def test_stage_4():
    permutations_seen = list(arg11._shuffles(["abc", "def", "g", "h"], {}))
    assert len(permutations_seen) == 36
    for mapping in permutations_seen:
        for group in ("abc", "def", "g", "h"):
            assert {mapping[k] for k in group} == set(group)
    report = arg11.audit()
    assert report["strata"] == {"1": 3, "2": 3, "3": 1, "4": 1}
    assert report["reader_sensitivity"]["fixture-A"]["red"]["N"] == 6
    assert report["reader_sensitivity"]["fixture-B"]["red"]["N"] == 3


def test_stage_5():
    # Three disjoint comparisons survive. Preserve a and c wherever each recurs.
    counts = Counter()
    for (a, b, c), (d, e, f) in product(permutations([0, 340, 3]), permutations([343, 12, 12])):
        pairs = [(a ^ b, c ^ d), (c ^ d, e ^ f), (a ^ c, e ^ f)]
        counts[sum(x == y and x != 0 and x in arg11.MESSAGES for x, y in pairs)] += 1
    assert counts == {0: 32, 1: 4}
    assert arg11.audit()["consensus"]["red"]["histogram"] == {str(k): v for k, v in counts.items()}
    d = arg11.controls()
    lock = arg11.lock(d)
    d["relations"][0]["labels"][0] = "blue"
    with pytest.raises(ValueError, match="changed label lock"):
        arg11.analyze(d, lock, {k: "000000000" for k in d["strata"]})
