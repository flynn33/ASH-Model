from collections import Counter
import csv
import json
import pytest
from tools.runic.geometry import arg24 as a
from tools.runic.geometry.arg21 import Graph, bar
from tools.runic.geometry.release import release


def test_bends_and_incidence():
    assert a.feature(None) is None
    center, right = (0, 0), (1, 0)
    for tip, key in (((1, 1), "100"), ((-1, 1), "010"), ((0, 1), "001")):
        assert a.feature(Graph(((center, right), (center, tip))))[:3] == key
    assert a.feature(bar(0, 0))[6] == "1"
    assert a.feature(bar(0, 1))[6] == "0"
    assert a.feature(bar(4, 4))[2:4] == "11"
    with pytest.raises(ValueError):
        a.word([1]*9)


def test_graph_change_keeps_word_but_not_paths():
    worlds = [g for key, g in a.drawings().items() if "-24:" in key]
    assert len({a.feature(g) for g in worlds}) == 1 and worlds[0].free != worlds[1].free
    assert a.feature(worlds[0]) == "110001001"
    resolved = a.freeze_check()
    assert len(resolved) == len(set(resolved.values())) == 6
    assert "07" not in resolved and "09" not in resolved


def test_reference_and_collision():
    assert not a.translated(0, 0)
    assert not a.translated(0b000110110, 0b101100100)
    assert a.translated(0b000110110, 0b101100010)


def test_all_orders_and_release():
    files = release(24, a.build)
    for filename, data in files.items():
        assert (a.STUDY/filename).read_bytes() == data.encode()
    orders = list(csv.DictReader(files["relabelings.csv"].splitlines()))
    assert len({r["order"] for r in orders}) == 5040
    assert sorted(Counter(r["lines"] for r in orders).values()) == [168]*30
    result = json.loads(files["checks.json"])
    assert result["comparison"]["observed"] is None
    assert result["controls"]["orbits"] == 16
    assert len(list(csv.DictReader(files["orbit-pairs.csv"].splitlines()))) == 28
