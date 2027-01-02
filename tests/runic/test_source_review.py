from collections import Counter
from fractions import Fraction as Q
import csv

import pytest

from tools.runic import angular_controls as angular
from tools.runic import source_review as source


def test_inventory_and_exclusion_closure():
    assert source.verify() == {"sequences.csv": 48, "splits.csv": 4, "review.csv": 24, "pair-exclusions.csv": 276}
    data = source.tables()
    seq = data["sequences.csv"]
    assert {r["position"] for r in seq if r["separator_after"] != "none reported"} == {8, 16, 24}
    assert all(r["source_id"] == "RUNOR-VG207" for r in seq if r["separator_after"] != "none reported")
    assert [r["reading"] for r in seq if r["position"] == 24] == ["o", "d"]
    review = data["review.csv"]
    assert sum(r["machine_readings"] for r in review) == 52
    assert sum(r["machine_readings"] == 0 for r in review) == 12
    assert all(r["primary"] == "excluded" and r["reason"] for r in review)
    pairs = data["pair-exclusions.csv"]
    assert len({frozenset((r["left"], r["right"])) for r in pairs if r["status"] == "excluded"}) == 276
    with (source.DATA/"relations.csv").open(encoding="utf-8") as f:
        glosses = list(csv.DictReader(f))
    assert len(glosses) == 4 and all(r["relation_status"] == "exploratory gloss only" for r in glosses)
    assert not any("headword" in r or "relation_status" in r for r in seq+review)


def test_family_reuse_and_leakage():
    rows = source.tables()["splits.csv"]
    registry = source.Catalogue.load()
    for wrong in (rows[:-1], rows + [rows[0]], rows[:-1]+[dict(rows[-1], role="development")],
                  rows[:-1]+[dict(rows[-1], family_id="STONE-G88", role="development")]):
        with pytest.raises(ValueError):
            source.validate_splits(wrong, registry.sources)


def test_exact_negative_controls():
    rows, groups = angular.audit()
    assert source.export(rows) == (source.DATA/"control-pool.csv").read_text(encoding="utf-8")
    assert angular.render() == (source.DATA/"angular-controls.svg").read_text(encoding="utf-8")
    assert groups == [["2", "3", "5"], ["6", "9"]]
    assert [rows[i]["junctions"] for i in (2, 3, 5)] == [0, 1, 0]
    for level in (1, 2, Q(1, 19), Q(399, 100)):
        lines = angular.frame(4, 4, level)
        assert angular.score(lines) == (Q(12, 25), 1, Q(25, 2))
        assert sorted(Counter(p for line in lines for p in line).values()) == [2, 2, 2, 2, 3, 3]
    with pytest.raises(ValueError):
        angular.frame(4, 4, 4)
