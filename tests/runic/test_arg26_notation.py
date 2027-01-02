"""Independent small fixtures and exhaustive checks of the engineered notation."""
import csv
from fractions import Fraction
from io import StringIO
import json

import pytest

from tools.runic.applications import notation as n


def test_station_order_and_geometric_toggle():
    # A reversed vertical spine, a half-unit spacing and one crossed station.
    arms = [((0, Fraction(i, 2)), (Fraction(-1, 2), Fraction(i, 2)))
            for i in range(1, 10)]
    arms[2] = ((Fraction(1, 2), Fraction(3, 2)), arms[2][1])
    arms.insert(6, ((0, Fraction(11, 2)), (0, 0)))
    staff = n.Staff.parse(arms)
    assert staff.word == (0, 0, 1, 0, 0, 0, 0, 0, 0)
    # Row one extends 1, 2 and 4, while station 3 contracts to the spine.
    changed = staff.apply((1, 0, 0, 0))
    assert changed[1][1] == (Fraction(1, 2), Fraction(1, 2))
    assert changed[3][1] == (0, Fraction(3, 2))
    assert n.Staff.parse(changed).word == (1, 1, 0, 1, 0, 0, 0, 0, 0)


@pytest.mark.parametrize("label,lines", tuple(n.malformed()))
def test_malformed_layout_rejected(label, lines):
    with pytest.raises(ValueError):
        n.Staff.parse(n.transformed(lines))


def test_exhaustive_notation():
    files = n.run()
    summary = json.loads(files["notation-summary.json"])
    assert summary["admissible"] == 256
    assert summary["translations"] == 4096
    assert summary["compositions"] == 65536
    words = list(csv.DictReader(StringIO(files["notation-words.csv"])))
    assert len(words) == 512
    for i, row in enumerate(words):
        assert row["read"] == row["transformed"] == f"{i:09b}"
        if i.bit_count() % 2:
            assert all(row[f"m{m:04b}"] == "" for m in range(16))
        else:
            assert int(row["m0000"]) == i
            assert int(row["m1000"]) == i ^ 0b111100000
            assert len({row[f"m{m:04b}"] for m in range(16)}) == 16
    recovery = list(csv.DictReader(StringIO(files["notation-recovery.csv"])))
    assert len(recovery) == 48
    assert len({r["anchor"] for r in recovery}) == 16
    for r in recovery:
        flips = int(r["flips"])
        expected = (16, 144, 576)[flips]
        assert int(r["cases"]) == int(r["unknown_anchor_abstained"]) == expected
        assert int(r["parity_rejected"]) == (expected if flips == 1 else 0)
        assert int(r[("exact", "corrected", "uncorrectable")[flips]]) == expected
