"""ARG-29. Cross-check topology, geometric addresses and complete retrieval."""
from collections import Counter, defaultdict
import csv
import json

import pytest

from ash_model import bits, code
from tools.runic.language import memory as m


def test_nonunique_backbones_and_independent_symmetries():
    examples = {
        "loop": ("01111000", "11100001"),  # start at the next corner
        "fork": ("110001", "011100"),      # relabel the three arms
        "rails": ("01011100", "00111010"),  # swap and reverse the rails
    }
    for family, (left, right) in examples.items():
        assert m.canonical(family, left) == m.canonical(family, right)
        for through in (False, True):
            g = m.graph(m.segments(family, left, "plain"), through)
            h = m.graph(m.segments(family, right, "query"), through)
            assert sum(len(r) == max(map(len, g.runs)) for r in g.runs) >= 2
            assert m.describe(g) == m.describe(h)
            assert m.describe(g)[2] == int(m.canonical(family, left), 2)
            assert ("F" if through else "J") in m.describe(g)[1]
        missing = m.segments(family, left, "plain")[:-1]
        with pytest.raises(ValueError):
            m.describe(m.graph(missing, True))


def test_ash_routes_are_permutations_within_family():
    # Full payload space, including addresses outside the generated templates.
    for family in range(3):
        visits = Counter()
        for value in range(256):
            first, second = m.staff_word(family), m.staff_word(value)
            assert bits.bits_to_int(second[:-1]) == value and bits.is_integrity_valid(second)
            group, orbit, residual = m.orbit_address((first, second))
            assert group == family and 0 <= orbit < 16 and 0 <= residual < 16
            anchor = code.coset_representative(second)
            assert code.translate(anchor, code.encode(bits.int_to_bits(residual, length=4))) == second
            visits[orbit, residual] += 1
        assert len(visits) == 256 and set(visits.values()) == {1}


def test_stable_record_sets_and_accounting():
    files = m.run()
    stats = json.loads(files["memory-summary.json"])
    assert stats["through"] == stats["joined"]
    inventory = {r["id"]: r for r in csv.DictReader(files["memory-keys.csv"].splitlines())}
    records, queries = defaultdict(set), {}
    paths = list(csv.DictReader(files["addresses.csv"].splitlines()))
    assert len({r["id"] for r in paths}) == len(inventory) == len(paths) == 2 * (190+118)
    for r in paths:
        meta = inventory[r["id"]]
        values = [m.FAMILIES.index(r["family"]), int(meta["pattern"], 2)]
        assert r["key"] == ".".join(f"{v:08b}{v.bit_count() % 2}" for v in values)
        assert meta["ordered"] == meta["staff"]
        if r["kind"] == "record":
            records[r["rule"], r["key"]].add(r["id"])
        else:
            queries[r["id"]] = r
    assert len(records) == 2*95 and all(len(group) == 2 for group in records.values())
    assert len(queries) == 2*118
    counts = Counter()
    for row in csv.DictReader(files["memory-queries.csv"].splitlines()):
        q = queries[row["id"]]
        method = row["method"]
        counts[row["id"], method] += 1
        truth = records[q["rule"], q["key"]]
        assert truth == set(row["expected"].split()) == set(q["expected"].split())
        returned = set(row["returned"].split())
        assert returned <= truth
        if method != "first":
            assert returned == truth
        assert int(row["probes"]) == int(method != "scan")
        if method in {"staff", "ordered", "orbit_residual"}:
            assert int(row["inspected"]) == len(truth)
    assert len(counts) == len(queries) * len(m.BUCKETS) and set(counts.values()) == {1}
    methods = stats["through"]["methods"]
    assert methods["scan"]["work"] == 190*118
    assert methods["first"]["missed_ids"] > 0
    for key, result in methods.items():
        assert result["work"] == result["inspected"] + result["probes"]
        assert result["index_bytes"] == (2*(191 + m.BUCKETS[key]) if key != "scan" else 0)
        assert result["unsupported"] == 23 and result["false_ids"] == 0
    # Independently count postings from uncompressed roles, with no staff decoding.
    extra = list(csv.DictReader(files["memory-supplementary.csv"].splitlines()))
    assert len(extra) == 140
    masks = set()
    for row in extra:
        mask = sum(1 << (8-int(i)) for i in row["positions"].split())
        assert mask.bit_count() == 4 and 0 < mask < 256
        masks.add((row["rule"], mask))
        buckets = Counter()
        lookups = []
        for item in inventory.values():
            if item["rule"] == row["rule"]:
                bucket = item["family"], int(item["pattern"], 2) & mask
                if item["style"] == "query":
                    lookups.append(bucket)
                else:
                    buckets[bucket] += 1
        assert int(row["work"]) == sum(1+buckets[k] for k in lookups)
        assert int(row["index_bytes"]) == methods["orbit"]["index_bytes"]
        assert int(row["exact"]) == len(lookups)
        if mask == 15:
            assert int(row["work"]) == methods["truncated"]["work"]
    assert len(masks) == len(extra)
    cheaper = sum(int(r["work"]) < methods["orbit"]["work"] for r in extra[:70])
    tied = sum(int(r["work"]) == methods["orbit"]["work"] for r in extra[:70])
    sweep = stats["through"]["supplementary"]
    assert sweep["orbit_rank_including_self"] == cheaper+1
    assert sweep["versus_orbit"]["tied"] == tied
