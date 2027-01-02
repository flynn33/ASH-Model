from collections import Counter
import csv
from itertools import combinations, permutations
import json

import pytest

from tools.runic import arg06


def test_replay_and_tamper(tmp_path):
    arg06.check()
    for name in ("manifest.json", *arg06.outputs()):
        (tmp_path/name).write_bytes((arg06.BASE/name).read_bytes())
    (tmp_path/"pairs.csv").write_bytes(b"")
    with pytest.raises(ValueError, match="pairs.csv"):
        arg06.check(tmp_path)
    (tmp_path/"manifest.json").write_bytes(b"{}")
    with pytest.raises(ValueError, match="manifest"):
        arg06.check(tmp_path)


def test_direct_bit_permutations():
    # Independent of the Fano reduction. Read generator products from the published table.
    with (arg06.ROOT/"data/codewords.csv").open() as f:
        codes = {row["codeword"] for row in csv.DictReader(f)}
    with (arg06.BASE/"states.csv").open() as f:
        states = [r["state"] for r in csv.DictReader(f)]
    deltas = [f"{int(a, 2) ^ int(b, 2):09b}" for a, b in combinations(states, 2)]
    eligible = [d for d in deltas if d[7] == "0" and d[:7].count("1") in (3, 4)]
    assert len(deltas) == 276 and len(eligible) == 74
    # Order maps source index to destination, as in arg04.designs.
    values = []
    for destinations in permutations(range(7)):
        order = sorted(range(7), key=destinations.__getitem__)
        values.append(sum("".join(d[i] for i in order)+d[7:] in codes for d in eligible))
    assert values == json.loads((arg06.BASE/"permutation-counts.json").read_bytes())
    assert Counter(values) == {13: 672, 14: 1680, 15: 1344, 16: 1008, 18: 336}
