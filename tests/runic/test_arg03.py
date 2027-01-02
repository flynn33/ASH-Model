"""Synthetic catalogue, exclusions and independent orbit checks."""
from collections import Counter
import csv
import json

import pytest

from tools.runic import arg03


def test_stage_1():
    data = arg03.control_rows()
    states = arg03.audit(**data)["states"]
    assert [s["identity"] for s in states] == data["slots"]
    assert len([s for s in states if s["state"] is None and s["reason"]]) == 18
    rows = data["rows"]
    for invalid in (rows[:-1], rows+[rows[0]], [dict(rows[0], form=rows[1]["form"]), *rows[1:]],
                    [*rows[:-1], dict(rows[-1], reason="")], [dict(rows[0], reason="excluded"), *rows[1:]]):
        with pytest.raises(ValueError):
            arg03.audit(**dict(data, rows=invalid))


def test_stage_2():
    with (arg03.ROOT/"data/ash-state-reference.csv").open(newline="") as stream:
        for row in csv.DictReader(stream):
            if row["integrity_valid"] == "0":
                with pytest.raises(ValueError, match="parity"):
                    arg03.describe(row["bits"])
            else:
                d = arg03.describe(row["bits"])
                assert d["features"] + d["parity"] == row["bits"]
                assert d["representative"] == row["coset_representative"]
                assert d["decode"] == row["decoder_status"]
                assert d["distance"] == int(row["nearest_code_distance"])
    for bad in (0, None, "00000000", "000000002", "00000000 "):
        with pytest.raises(ValueError):
            arg03.describe(bad)


def test_stage_3():
    result = arg03.audit(**arg03.control_rows())
    pairs = result["pairs"]
    assert len(pairs) == len({(p["left"], p["right"]) for p in pairs if p["left"] < p["right"]}) == 276
    assert result["counts"] == dict(missing=261, collision=1, eligible=6, other=8)
    assert all(p["reasons"] and not p["eligible"] for p in pairs if p["category"] == "missing")
    repeated, = [p for p in pairs if p["category"] == "collision"]
    assert repeated["same_orbit"] and not repeated["message"] and not repeated["eligible"]
    assert not arg03.pair("000000000", "111111101")["eligible"]


def test_stage_4():
    baseline = json.loads((arg03.ROOT/"docs/ash-runic-geometry/baseline.json").read_text())
    for case in baseline["fixtures"]:
        p = arg03.pair(case["left"], case["right"])
        assert p["same_orbit"] == case["same_orbit"]
        assert p["difference"] == case["difference"]
        assert p["message"] == ("0010" if case["same_orbit"] else None)
    a = arg03.describe("000000000")
    with pytest.raises(ValueError, match="inconsistent"):
        arg03._difference(a, dict(a, syndrome="11111"))


def test_stage_5():
    inputs = arg03.control_rows()
    output = arg03.audit(**inputs)
    assert Counter(r["category"] for r in output["pairs"]) == output["counts"]
    with (arg03.ROOT/"data/codewords.csv").open(newline="") as stream:
        messages = {row["codeword"]: row["message"] for row in csv.DictReader(stream)}
    for p in output["pairs"]:
        if p["category"] == "missing":
            continue
        diff = "".join(str(int(a != b)) for a, b in zip(p["left_state"], p["right_state"]))
        assert p["support"] == [i for i, bit in enumerate(diff, 1) if bit == "1"]
        assert p["same_orbit"] == (diff in messages)
        assert p["message"] == (messages.get(diff) if diff.count("1") else None)
    inputs["rows"][-1]["reason"] = "altered"
    assert arg03.audit(**inputs)["input_sha256"] != output["input_sha256"]
