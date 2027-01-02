"""Independent checks of ASH quotient information, dashing and product counts."""
from collections import Counter
import csv
from io import StringIO
from itertools import product
import json

import numpy as np
import pytest

from ash_model import adinkra, bits, code
from tools.runic.geometry.release import STUDIES
from tools.runic.language import projection as p


@pytest.fixture(scope="module")
def files():
    return p.run()


def rows(files, suffix):
    return list(csv.DictReader(StringIO(files[f"projection-{suffix}.csv"])))


def test_register_and_full_fiber_bijection(files):
    words = rows(files, "words")
    assert len(words) == 512
    raw, valid = Counter(), Counter()
    for i, row in enumerate(words):
        v, m, eighth = int(row["vertex"]), int(row["residual"], 2), int(row["eighth"])
        assert int(row["word"], 2) == i
        assert eighth == ((i >> 1) & 1)
        raw[v, m, eighth] += 1
        if i.bit_count() % 2 == 0:
            valid[v, m] += 1
        for msg, mask in code.MESSAGE_CODEWORD_PAIRS:
            after = int(row["m"+p.binary(msg)])
            assert after == i ^ bits.bits_to_int(mask)
            assert int(words[after]["vertex"]) == v
            assert int(words[after]["residual"], 2) == m ^ bits.bits_to_int(msg)
    assert raw == Counter(product(range(16), range(16), (0, 1)))
    assert valid == Counter(product(range(16), repeat=2))
    with (STUDIES.parent / "register/v1/occurrences.csv").open(encoding="utf8", newline="") as f:
        baseline = {(r["rule"], int(r["input_no"])): r["input_word"]
                    for r in csv.DictReader(f) if r["translation_no"] == "0"}
    register = rows(files, "register")
    assert len(register) == 50
    assert {(r["rule"], int(r["source"][1:])): r["word"] for r in register} == baseline
    for r in register:
        source = words[int(r["word"], 2)]
        assert all(r[k] == source[k] for k in ("vertex", "residual", "eighth"))


def test_signs_against_full_garden_operators(files):
    # Build symmetric 16x16 signed operators and multiply them on actual matrix indices.
    zero = np.zeros((8, 8), dtype=int)
    operators = [np.block([[zero, a], [a.T, zero]]) for a in adinkra.garden_matrices()]
    iso = adinkra.quotient_matrix_isomorphism()
    indices = {**iso["boson_map"], **{v: 8+i for v, i in iso["fermion_map"].items()}}
    assert len({(e["even"], e["odd"]) for e in rows(files, "edges")}) == 64
    walks = rows(files, "walks")
    assert len(walks) == 256
    assert sum(r["swapped_sign"] != "" for r in walks) == 240
    for row in walks:
        i = indices[row["vertex"]]
        colors = [int(c)-1 for c in row["colors"].split()]
        assert colors == [j for j, b in enumerate(row["mask"][:7]+row["mask"][8:]) if b == "1"]
        vector = np.eye(16, dtype=int)[i]
        for color in colors:
            vector = vector @ operators[adinkra.QUOTIENT_TO_MATRIX_COLOR[color]]
        assert vector[i] == int(row["sign"])
        if colors:
            assert int(row["swapped_sign"]) == -int(row["sign"])
        else:
            assert row["sign"] == "1"
    vertices = rows(files, "vertices")
    assert {int(v["relative_sign_bits"], 2) for v in vertices} == set(range(16))
    assert json.loads(files["projection-summary.json"])["negative_squares"] == 112


def test_punctures_and_lifted_cube_counts(files):
    summary = json.loads(files["projection-summary.json"])
    controls = summary["punctures"]
    assert [r["station"] for r in controls if r["bipartite"] or r["doubly_even"]] == [8]
    for r in controls:
        assert r["parity_inverse_of_512"] == 256
        assert r["distance"] == (4 if r["station"] == 8 else 3)
        assert r["even_masks"] == (16 if r["station"] == 8 else 8)
    dims = summary["dimensions"]
    assert [d["dimension"] for d in dims] == [9, 10, 11, 12]
    for d in dims:
        n = d["dimension"]
        assert d["words"] == d["reconstructed"] == 2**n
        assert d["valid"] == 2**(n-1)
        assert d["translations"] == 16 * d["words"]
        assert d["edges"] == 16 * d["full_edges"] == n * 2**(n-1)
        assert d["full_vertices"] == d["words_per_vertex"] == 2**(n-4)
        assert d["valid_per_vertex"] == 2**(n-5)
        assert d["collapsed_edges"] == (n-8) * 2**(n-1)
        assert (d["projected_vertices"], d["projected_edges"]) == (16, 64)
        assert d["edges"] == d["collapsed_edges"] + d["multiplicity"] * d["projected_edges"]


def test_pair_inventory_against_all_saved_translations(files):
    # Independent of the vertex and residual calculation. Join on the original result words.
    with (STUDIES.parent / "register/v1/occurrences.csv").open(encoding="utf8", newline="") as f:
        events = [r for r in csv.DictReader(f) if r["translation_no"] != "control"]
    source, lookup = {}, {}
    for r in events:
        key = r["rule"], f"I{int(r['input_no']):02d}"
        source[key] = r
        lookup[key, r["output_word"]] = r["message"]
    pairs = rows(files, "pairs")
    assert len(pairs) == len({(r["left"], r["right"]) for r in pairs}) == 300
    assert all(r["left"] < r["right"] for r in pairs)
    for r in pairs:
        for rule in ("through", "joined"):
            a, b = (rule, r["left"]), (rule, r["right"])
            for key, suffix in [(a, "a"), (b, "b")]:
                assert source[key]["input"] == r["name_"+suffix]
                assert source[key]["meaning"] == r["meaning_"+suffix]
            assert r[rule] == lookup.get((a, source[b]["input_word"]), "unreachable")
            assert r[rule] == lookup.get((b, source[a]["input_word"]), "unreachable")
    assert sum(r["through"] == r["joined"] and r["joined"] not in {"0000", "unreachable"}
               for r in pairs) == 11
