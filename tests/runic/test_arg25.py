import csv
import json
from copy import deepcopy
from itertools import permutations
import pytest
from tools.runic.geometry import arg25 as a
from tools.runic.geometry.release import release


def test_no_reference_leak_and_role_consistent_ties():
    dev = [[1, 1, -2, 3], [1, 1, -2, -1]]
    index = a.windows(dev)
    suffix, counts, names, ref = a.geometry([1, 1, -2], index)
    assert suffix == (1, 1, -2) and len(names) == 2 and ref is None
    assert a.rank(counts) == [-1, 3]
    assert a.predict([1, 1, -2], index)["ash"] == []
    for word in dev:
        assert a.state(tuple(word)) == a.state(tuple(-x for x in word))


def test_artificial_nonzero_and_collision_filters():
    candidates = {k: "000000000" for k in a.ALPHABET}
    candidates[-1] = "111100000"
    candidates[1] = "000000011"
    scores = {k: int(k == 3) for k in a.ALPHABET}
    top, keep, verdict = a.restrict("000000000", candidates, scores, a.ORDER)
    assert top == keep == [-1]
    assert verdict[3] == "collision" and verdict[1] == "outside orbit"


def test_tamper_and_invalid_turn():
    answers = deepcopy(a.read("answers.json"))
    answers["rows"][0]["turn"] = 0
    with pytest.raises(ValueError):
        a.replay(answers)
    with pytest.raises(ValueError):
        a.chain((0,))
    with pytest.raises(ValueError):
        a._verify_chain([(0, 0), (1, 1), (1, 0), (0, 1)])


def test_all_methods_and_commitment_replay():
    files = release(25, a.build)
    assert all((a.STUDY/name).read_bytes() == data.encode() for name, data in files.items())
    rows = list(csv.DictReader(files["scores.csv"].splitlines()))
    orders = list(csv.DictReader(files["orders.csv"].splitlines()))
    assert len(rows) == 9 and len(orders) == 5040
    assert [r["order"] for r in orders] == ["".join(p) for p in permutations("1234567")]
    for row in rows:
        if row["method"] != "local":
            assert sum(int(row[k]) for k in ["gains", "losses", "unchanged"]) == int(row["cases"])
    answers = json.loads(files["answers.json"])
    assert len(answers["groups"]) == len(a.read("masked.json")["packets"])
    for group in answers["groups"]:
        if "independent" in group["by_family"]:
            assert group["by_family"]["independent"]["distinct"] == 6
