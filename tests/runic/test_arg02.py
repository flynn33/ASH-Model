"""The marked radial grid is a lossless control, isolated from historical readings."""
from fractions import Fraction
import pytest

from tools.runic import arg02


def test_all_payloads_and_inverse():
    for i in range(256):
        s = arg02.payload(f"{i:08b}")
        assert s[7] == str(i & 1) and s.count("1") % 2 == 0
        if i:
            assert arg02.encode(arg02.draw(s)) == s
        else:
            with pytest.raises(ValueError):
                arg02.draw(s)
    assert len(set(r["state"] for r in arg02.audit()["rows"])) == 24


def test_scale_translation_orientation():
    for lines in arg02.controls().values():
        bar = Fraction(7, 31)
        moved = [[(4+bar*x, -2+bar*y), (4, -2)] for _, (x, y) in reversed(lines)]
        assert arg02.encode(moved, unit=bar, origin=(4, -2)) == arg02.encode(lines)
    assert arg02.encode([[(1, 1), (0, 0)]]) == "010000001"
    assert arg02.encode([[(-1, 1), (0, 0)]]) == "000000011"


def test_unknown_exclusions():
    ray = [(0, 0), (0, 2)]
    for lines in ([], [ray, ray], [[(1, 1), (0, 2)]], [[(0, 0), (0, 1)]]):
        with pytest.raises(ValueError):
            arg02.encode(lines)
    for kwargs in (dict(ambiguous=True), dict(unit=0), dict(unit=-1), dict(unit=True)):
        with pytest.raises(ValueError):
            arg02.encode([ray], **kwargs)
    for bad in ("011", "00000000x", "100000000"):
        with pytest.raises(ValueError):
            arg02.draw(bad)


def test_empty_iterator_rejected():
    with pytest.raises(ValueError, match="empty"):
        arg02.encode(iter([]))
