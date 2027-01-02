"""Independent constraints on ARG-26 D retrieval and its finite workload."""
import csv
import json
from collections import Counter

import pytest

from ash_model.bits import int_to_bits
from ash_model.code import coset_representative
from tools.runic.applications import retrieval as r


def test_radius_and_orbit_keys_cover_the_even_hyperplane():
    codes = r.orbit_ids()
    assert len(codes) == 256 and set(codes.values()) == set(range(16))
    representatives = {}
    for state, key in codes.items():
        rep = coset_representative(int_to_bits(state))
        assert representatives.setdefault(key, rep) == rep
        neighbors = {(state >> 1) ^ mask for mask in r.RADIUS_TWO}
        assert len(neighbors) == len(r.RADIUS_TWO) == 37
        assert neighbors == {s >> 1 for s in codes if (s ^ state).bit_count() <= 2}
    assert len(set(representatives.values())) == 16


def test_order_reversal_contact_role_and_malformed_comb():
    sample = r.segments("TTX", "query")
    a = r.graph(sample, True)
    b = r.graph(r.segments("TTX", "oblique"), True)
    c = r.graph(r.segments("TXT", "oblique"), True)
    d = r.graph(sample, False)
    assert r.incidence(a) == r.incidence(b) == "FTT"
    assert r.incidence(c) == "TFT" and r.incidence(d) == "JTT"
    assert r.ordered_key(a) == r.ordered_key(b) == r.ordered_key(d) == 9
    assert r.ordered_key(c) == 10
    assert r.contact_bit(a) == 1 and r.contact_bit(c) == 0
    with pytest.raises(ValueError):
        r.incidence(r.graph(sample + [((17, 1), (18, 1))], True))


def test_every_query_compared_to_complete_record_pairs():
    files = r.run()
    stats = json.loads(files["retrieval-summary.json"])
    assert set(stats) == {"through", "joined"}
    assert stats["through"] == stats["joined"]
    cases = Counter()
    for row in csv.DictReader(files["retrieval-queries.csv"].splitlines()):
        expected, returned = map(lambda s: set(s.split()), (row["expected"], row["returned"]))
        assert len(expected) in {0, 2}
        assert returned <= expected and int(row["false"]) == 0
        assert int(row["missed"]) == len(expected - returned)
        if len(row["pattern"]) == 9:
            assert expected == set()
        if row["method"] in {"feature", "feature+B", "orbit", "orbit+B"}:
            # Only the vertical record shares the query's perpendicular feature.
            assert returned == {i for i in expected if int(i) % 2 == 0}
        else:
            assert returned == expected
        cases[row["rule"], row["method"], row["pattern"]] += 1
    totals = stats["through"]
    methods = totals["methods"]
    assert len(cases) == 2 * len(methods) * 552 and set(cases.values()) == {1}
    assert (totals["records"], totals["unsupported"], totals["targets"]) == (450, 327, 450)
    assert methods["scan"]["work"] == 450 * 552
    assert methods["hamming"]["probes"] == 37 * 552
    for arm in r.METHODS:
        count = methods[arm.name]
        assert count["work"] == count["probes"] + count["inspected"]
        assert count["index_bytes"] == (1926 if arm.field else 0)
        assert count["packed_bytes"] <= count["index_bytes"]
