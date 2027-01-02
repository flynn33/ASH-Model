"""Independent decisions and negative fixtures for linked angular recurrence."""
from collections import Counter
import csv
from itertools import combinations, pairwise, product
import json

import pytest

from tools.runic.geometry import arg22, paths, release
from tools.runic.geometry.arg21 import Graph


def test_canonicalization_is_global():
    seq = (("through", "branch", 1, 2), ("bend", "bend", -2, 3))
    reverse = (("bend", "bend", -2, -3), ("branch", "through", 1, -2))
    reflected = tuple((a, b, d, -s) for a, b, d, s in seq)
    expected = paths.canonical(seq)[0]
    assert all(paths.canonical(other)[0] == expected for other in (reverse, reflected))
    assert paths.canonical((seq[0], reflected[1]))[0] != expected
    with pytest.raises(ValueError, match="inconsistent"):
        paths.compose([(0, 1), (0, 1)], (1, 0))
    with pytest.raises(ValueError):
        paths.Routes(Graph((((0, 0), (0, 0)),)))
    with pytest.raises(ValueError):
        paths.Routes(Graph((((0, 0), (2, 3)), ((0, 0), (4, 6)))))


def test_straight_passage_remains_visible():
    p, q, r, v = (0, 0), (1, 0), (5, 0), (8, 0)
    left, right, tip = (0, 3), (8, -1), (1, 3)
    runs = ((p, q, r, v), (left, p), (v, right), (q, tip), ((5, -3), r, (5, 4)))
    free = paths.Routes(Graph(runs, frozenset({r})))
    joined = paths.Routes(Graph(runs))
    a, b = free.records(), joined.records()
    path = (left, p, q, r, v, right)
    assert a[path] == b[path] and a[path]["kind"] == "2"
    assert a.keys() < b.keys()
    assert all(r in trail for trail in b.keys()-a.keys())
    assert all(free.links[u, r][0] == free.links[r, w][0]
               for trail in a for u, x, w in zip(trail, trail[1:], trail[2:]) if x == r)


def test_closed_trail_count_and_symmetry():
    ring = ((0, 0), (3, 0), (3, 3), (0, 3), (0, 0))
    routes = paths.Routes(Graph(tuple(pairwise(ring))))
    rows = routes.records()
    assert Counter(r["kind"] for r in rows.values()) == {"2": 4, "cycle": 1}
    assert len(routes.symmetries()) == 8
    for i, row in enumerate(rows.values()):
        row["id"] = i
    matches = list(routes.matches(rows, routes.symmetries(), "key"))
    assert len(matches) == 6 and all(m["symmetries"] for m in matches)


def test_labels_do_not_pool_assignments():
    left = {"A": {"x", "z"}, "B": {"y", "z"}}
    right = {"C": {"x", "y"}}
    mixed = arg22.compare(left, right)
    assert mixed["label"] == "conditional" and mixed["graph_dependent"]
    assert mixed["witnesses"]["x"] == dict(with_match=("A", "C"), without_match=("B", "C"))
    assert arg22.compare(left, {"C": {"z"}})["label"] == "positive"
    assert arg22.compare(left, {"C": {"other"}})["label"] == "negative"
    assert arg22.compare(left, {"C": {"z"}, "D": None})["label"] == "unresolved"
    assert arg22.compare({"E": set()}, {"D": None})["label"] == "empty"


def test_registered_pair_labels_and_full_release():
    base = release.STUDIES/"ARG-22"
    rebuilt = release.release(22, arg22.build)
    for key, value in rebuilt.items():
        assert (base/key).read_bytes() == value.encode()
    data = json.loads(rebuilt["paths.json"])
    records = list(csv.DictReader(rebuilt["recurrences.csv"].splitlines()))
    assert [(r["left"], r["right"]) for r in records] == list(combinations(sorted(data["positions"]), 2))
    for field, prefix in (("key", ""), ("shape", "shape_")):
        sets = {k: None if info is None else {r[field] for r in info["paths"] if r["kind"] == "2"}
                for k, info in data["drawings"].items()}
        for record in records:
            left, right = [[sets[name] for name in data["positions"][record[side]]]
                           for side in ("left", "right")]
            possible = [u & v for u, v in product(left, right) if u is not None and v is not None]
            unknown = len(possible) != len(left)*len(right)
            shared = set.union(*possible) if possible else set()
            common = set() if unknown else set.intersection(*possible)
            assert sorted(common) == json.loads(record[prefix+"robust"])
            assert sorted(shared) == json.loads(record[prefix+"possible"])
            if any(all(x == set() for x in group) for group in (left, right)):
                expected = "empty"
            elif unknown:
                expected = "unresolved"
            elif common:
                expected = "positive"
            elif not shared and set() not in left+right:
                expected = "negative"
            else:
                expected = "conditional"
            assert record[prefix+"label"] == expected
    assert Counter(r["label"] for r in records) == {"empty": 22, "unresolved": 5, "negative": 1}
    assert all(r["possible"] == r["shape_possible"] == "[]" for r in records)
    summary = data["order_controls"]
    assert summary["similarities"] == 56 and len(summary["false_ties"]) == 64
    assert [0, 16] in summary["false_ties"]
    controls = list(csv.DictReader(rebuilt["order-controls.csv"].splitlines()))
    for row in controls:
        counts = row["multiplicities"].split()
        assert len(counts) == 120 and int(row["orders"]) == 120-counts.count("0")
        assert int(row["repeated_in"]) == sum(int(x) > 1 for x in counts)
