"""Junction-only connectivity of ARG-01 straight segments."""
from copy import deepcopy

import pytest

from tools.runic.contact_graph import analyze
from tools.runic.scale_geometry import cases, scale


@pytest.fixture(scope="module")
def samples():
    return {key: case["geometry"] for key, case in cases()[0].items()}


def test_no_inferred_edges(samples):
    g = deepcopy(samples["grid/G"])
    assert analyze(g)["counts"] == [1, 2]
    g["contacts"][0]["alternatives"] = ["crossing"]
    assert analyze(g)["counts"] == [2]
    g["contacts"] = []
    g["gaps"] = [dict(status="unknown", adjacent=["a", "b"], ends=[None, None])]
    assert analyze(g)["counts"] == [2]
    assert analyze(samples["grid/F"])["counts"] == [1]


def test_distinct_partitions_and_missing_intermediate_counts(samples):
    assert analyze(samples["C/G88-A-09"]) == dict(
        assignments=4, partitions=4, counts=[1, 2, 3], choices=2, multiway=0,
        histogram={"1": 1, "2": 2, "3": 1})
    assert analyze(samples["A/G88-A-07"]) == dict(
        assignments=2, partitions=2, counts=[1, 4], choices=1, multiway=1,
        histogram={"1": 1, "4": 1})
    assert analyze(samples["A/G88-A-01"])["counts"] == [1, 3, 5, 7, 9]


def test_contact_can_change_without_changing_components(samples):
    for reader in "EF":
        g = deepcopy(samples[reader + "/G88-A-23"])
        result = analyze(g)
        assert result["partitions"] == 1 and result["histogram"] == {"1": 2}
        g["contacts"].reverse()
        for c in g["contacts"]:
            c["alternatives"].reverse()
        assert analyze(g) == result


def test_population_and_scale(samples):
    results = {key: analyze(g) for key, g in samples.items()}
    for key, g in samples.items():
        assert analyze(scale(g, "7/3", (13, -5))) == results[key]
    readings = [r for key, r in results.items() if not key.startswith(("grid/", "G88-A-11-C01@"))]
    assert len(readings) == 52
    assert sum(r["choices"] for r in readings) == 42
    assert sum(r["multiway"] for r in readings) == 19
    assert sum(r["assignments"] for r in readings) == 136
    assert sum(r["partitions"] for r in readings) == 128
    assert sum(len(r["counts"]) > 1 for r in readings) == 22
    assert sum(r["assignments"] for r in results.values()) == 146


@pytest.mark.parametrize("field,bad", [
    ("segments", ["a"]), ("segments", ["a", "b", "a"]), ("segments", ["a", "z"]),
    ("alternatives", []), ("alternatives", ["junction", "junction"]),
    ("alternatives", ["undecided"]), ("alternatives", "junction"),
])
def test_invalid_contact(samples, field, bad):
    g = deepcopy(samples["grid/G"])
    g["contacts"][0][field] = bad
    with pytest.raises(ValueError):
        analyze(g)


def test_duplicate_segment(samples):
    g = deepcopy(samples["grid/F"])
    g["segments"].append(g["segments"][0])
    with pytest.raises(ValueError):
        analyze(g)
