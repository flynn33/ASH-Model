from fractions import Fraction

import pytest

from tools.runic.arg17 import Witness, audit, check, shared_point


def test_joint_threshold_and_scale():
    check()
    expected = audit(shared_point(), exhaustive=True)
    assert expected["flags"] == ["variable"]
    assert expected["varying_bits"] == [1, 2]
    assert {s[:2] for s in expected["states"]} == {"00", "01", "10"}
    assert expected["states"]["000000000"] == ["middle"]
    for unit in (Fraction(1, 10**12), 10**12):
        assert audit(shared_point(unit), exhaustive=True) == expected
    for bad in (0, -1, False, 0.25):
        with pytest.raises(ValueError):
            list(shared_point(bad))


def test_incomplete_and_contradictory_domains():
    case = Witness("one", bits="11111111")
    rejected = Witness("singular", rejected="no support for a direction")
    gap = Witness("gap", unknown="missing continuation")
    for records in ([], [case], [rejected], [gap]):
        assert audit(iter(records))["flags"] == ["unresolved"]
    assert audit([], exhaustive=True)["flags"] == ["unresolved"]
    assert audit([case, gap], exhaustive=True)["flags"] == ["unresolved"]
    assert audit([rejected], exhaustive=True)["flags"] == ["always rejected"]
    assert audit([case, rejected], exhaustive=True)["flags"] == ["acceptance varies"]
    mixed = audit([*shared_point(), rejected, gap], exhaustive=True)
    assert mixed["flags"] == ["variable", "acceptance varies", "unresolved"]
    assert mixed["unknown"] == {"gap": gap.unknown}
    assert mixed["rejected"] == {"singular": rejected.rejected}
    with pytest.raises(ValueError, match="distinct"):
        audit([case, Witness("one", rejected="incompatible contact")])
    with pytest.raises(ValueError, match="boolean"):
        audit([case], exhaustive="false")


def test_malformed_outcomes_and_duplicate_states():
    for args in ({}, {"bits": "1111111x"}, {"bits": "1"*8, "unknown": "gap"},
                 {"rejected": ""}, {"bits": 1}):
        with pytest.raises(ValueError):
            Witness("invalid", **args)
    records = [Witness(name, bits="00000001") for name in ("joint", "crossing")]
    result = audit(records, exhaustive=True)
    assert result["flags"] == ["stable"]
    assert result["states"] == {"000000011": ["joint", "crossing"]}
