"""Independent canonical graph and embedding checks for the synthetic stars."""
from copy import deepcopy
from itertools import combinations
import json

import pytest

from tools.runic import arg13
from tools.runic.arg02 import controls
from ash_model.code import CODEWORDS


def _direct_quotient():
    # Puncture displayed slot 8, then compute the least integer of each coset.
    words = {int("".join(map(str, w[:7]+w[8:])), 2) for w in CODEWORDS}
    reps = [min(x ^ c for c in words) for x in range(256)]
    index = {x: i for i, x in enumerate(sorted(set(reps)))}
    return {(index[x], index[reps[x ^ (1 << (8-c))]], c)
            for x in index for c in range(1, 9) if x < reps[x ^ (1 << (8-c))]}


def test_stage_1():
    ref = arg13.reference()
    assert len(ref["edges"]) == 64
    assert set(map(tuple, ref["edges"])) == _direct_quotient()
    assert ref["matrix_colors"] == [1, 2, 3, 5, 4, 8, 6, 7]
    for name in ("edges", "cyclic"):
        for v in range(16):
            incident = [(b if a == v else a, c) for a, b, c in ref[name] if v in (a, b)]
            assert sorted(c for _, c in incident) == list(range(1, 9))
            assert sorted(w for w, _ in incident) == ref["odd" if v in ref["even"] else "even"]


def test_stage_2():
    lines = [((-1, 1), (1, -1)), ((1, 1), (-1, -1))]
    edges = arg13.graph(lines, [None, None])
    assert edges == [[0, 1, None], [2, 3, None]]
    ref = arg13.reference()
    assert arg13.solve(edges, ref) == "missing color"
    assert len(set(arg13.solve(edges, ref, colored=False))) == 4
    with pytest.raises(ValueError, match="repeated source"):
        arg13.solve([[0, 1, 2], [1, 0, 1]], ref)
    for key, rays in controls().items():
        assert arg13.star(rays) == arg13.star([pair[::-1] for pair in reversed(rays)])
        i = int(key[1:])-1
        assert sorted(c for a, b, c in arg13.star(rays)) == sorted((i+j) % 8+1 for j in range(i//8+1))


def test_stage_3():
    ref = arg13.reference()
    source = [[0, 1, 1], [0, 2, 2], [3, 4, 3]]
    image = arg13.solve(source, ref)
    assert arg13.valid(source, image, ref)
    duplicate = image.copy()
    duplicate[4] = duplicate[1]
    assert not arg13.valid(source, duplicate, ref)
    image[1], image[2] = image[2], image[1]
    assert not arg13.valid(source, image, ref)
    assert arg13.valid(source, image, ref, colored=False)
    diagnostics = arg13.audit()["diagnostics"]
    assert diagnostics["odd_cycle"]["uncolored"] == "odd cycle"
    assert diagnostics["capacity"]["uncolored"] == "partition capacity"
    assert diagnostics["repeated_color"]["colored"] == "repeated incident color"
    assert isinstance(diagnostics["repeated_color"]["uncolored"], list)


def test_stage_4():
    ref = arg13.reference()
    # A global permutation of color names preserves the number of color pairs
    # that admit an alternating four-cycle. These colorings differ even there.
    for name, count in (("edges", 28), ("cyclic", 4)):
        hits = 0
        for x, y in combinations(range(1, 9), 2):
            square = [[0, 1, x], [1, 2, y], [2, 3, x], [3, 0, y]]
            hits += isinstance(arg13.solve(square, ref, name=name), list)
        assert hits == count
    ref["cyclic"][0][2] = ref["cyclic"][1][2]
    with pytest.raises(ValueError, match="coloring"):
        arg13.solve([[0, 1, 1]], ref, name="cyclic")


def test_stage_5():
    report = json.loads(json.dumps(arg13.audit()))
    assert report["counts"] == {k: dict(tested=24, fit=24) for k in ("colored", "uncolored", "cyclic")}
    assert report["mappings"].keys() == controls().keys()
    lookup = {(a, b): c for a, b, c in _direct_quotient()}

    def replay(row):
        v = row["colored"]
        return len(v) == len(set(v)) == 1+len(row["source"]) and all(
            lookup.get(tuple(sorted((v[a], v[b])))) == c for a, b, c in row["source"])

    assert all(replay(r) for r in report["mappings"].values())
    altered = deepcopy(report["mappings"]["S24"])
    altered["colored"][0] = altered["colored"][1]
    assert not replay(altered)
