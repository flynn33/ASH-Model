"""Exact global permutation checks and dependency counterexamples."""
from collections import Counter
from itertools import permutations

import pytest

from tools.runic import arg03, arg04


def test_stage_1():
    data = arg03.control_rows()
    for r in data["rows"]:
        r.update(state="000000000", reason=None)
    result = arg04.compare(**data)
    assert result["N"] == 0 and result["exclusions"] == {"collision": 276}
    assert result["rate"] is result["upper_tail"] is None
    for k in range(1, 8):
        state = "1"*k + "0"*(8-k) + str(k % 2)
        data["rows"][0]["state"] = state
        assert arg04.compare(**data)["N"] == (23 if k in (3, 4) else 0)


def test_stage_2():
    one = arg04.global_null([(1, 2, 7)])
    assert one["N"] == one["S"] == 1
    assert one["mean"] == one["upper_tail"] == "1/5"
    order, independent = arg04.designs()
    assert len(order) == 5040 and len(independent) == 30
    assert Counter(order) == Counter({d: 168 for d in independent})
    assert arg04.compare(**arg03.control_rows())["histogram"] == {"0": 4032, "6": 1008}


def test_stage_3():
    seven = arg04.global_null(arg04.LINES)
    assert seven["upper_tail"] == "1/30" and seven["ties"] == 168
    assert seven["excess"] == "28/5" and seven["rate_excess"] == "4/5"
    miss = arg04.global_null([(1, 2, 3)])
    assert miss["S"] == 0 and miss["upper_tail"] == "1" and miss["ties"] == 4032
    for triple in [(1, 2, 8), (1, 1, 3), (True, 2, 3)]:
        with pytest.raises(ValueError):
            arg04.global_null([triple])


def test_stage_4():
    a, b, c = [arg03.control_rows() for _ in range(3)]
    for sample, family in ((b, "matched"), (c, "replication")):
        for r in sample["rows"]:
            r["family"] = family
    b["rows"][0].update(state=None, reason="missing")
    strata = {k: [[2, "upright", 1]]*2 for k in a["slots"]}
    report = arg04.compare_samples(a, b, c, strata=strata)
    assert report["samples"]["primary"]["N"] == 6
    assert report["primary_matched_subset"]["N"] == report["controls_matched_subset"]["N"] == 4
    assert a["slots"][0] in report["unmatched"]
    with pytest.raises(ValueError, match="dependent"):
        arg04.compare_samples(a, b, a, strata=strata)
    strata[a["slots"][1]] = [[2, "upright", 1], [4, "upright", 1]]
    with pytest.raises(ValueError, match="unmatched"):
        arg04.compare_samples(a, b, c, strata=strata)


def test_stage_5():
    # Directly move all seven coordinates of every eligible difference.
    data = arg03.control_rows()
    data["rows"][4]["state"] = "101010100"
    report = arg04.compare(**data, trace=True)
    diffs = [pair["difference"] for pair in report["eligible"]]
    for p, score in zip(permutations(range(7)), report["counts_by_permutation"], strict=True):
        moves = ["".join(d[p.index(i)] for i in range(7)) + d[7:] for d in diffs]
        assert sum(int(d, 2) in arg03.MESSAGES for d in moves) == score
