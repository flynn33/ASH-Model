"""Recount candidates by parity checks, independently of minimum representatives."""
from collections import Counter
import csv
import pytest

from tools.runic import arg19
from ash_model.code import syndrome


def test_orbit_query_grid():
    assert arg19.table() == arg19.OUTPUT.read_bytes()
    with arg19.OUTPUT.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 254
    counts = Counter()
    for n, row in enumerate(rows, 1):
        v = row.pop("visible")
        own = row.pop("visible_orbit")
        assert v == f"{n:08b}" + str(n.bit_count()%2)
        absent = 8-n.bit_count()
        assert int(row.pop("absent")) == absent
        assert len(row) == 16 and row["orbit_"+own] == "-"
        ids = {syndrome(tuple(map(int, k[6:]))): val for k, val in row.items()}
        assert len(ids) == 16
        assert sum(i != "-" for i in ids.values()) == absent
        for i, bit in enumerate(v[:8]):
            if bit == "0":
                changed = list(map(int, v))
                changed[i] = 1
                changed[8] ^= 1
                assert ids[syndrome(changed)] == str(i+1)
        counts[absent] += 1
    assert sum(counts.values())*16 == 4064
    assert sum(k*n for k, n in counts.items()) == 1016


def test_invalid_visible_or_full_panel():
    assert arg19.candidates("111111110") == {}
    assert set(arg19.candidates("000011011").values()) == {1, 2, 3, 4, 7}
    for v in ("000000000", "111110000", "", "000002", "000011010"):
        with pytest.raises(ValueError):
            arg19.candidates(v)
