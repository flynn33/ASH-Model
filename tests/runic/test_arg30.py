"""Check saved ARG-30 native evidence using only the committed reference data."""
from collections import Counter, defaultdict
import csv
from itertools import product
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
STUDY = ROOT / "docs/ash-runic-geometry/studies/ARG-27-31"
ENGINE = STUDY / "engines"
ARMS = ("direct", "staff", "orbit")


def rows(path):
    with path.open(encoding="utf8", newline="") as stream:
        return list(csv.DictReader(stream))


MASKS = tuple(int(r["codeword"], 2) for r in rows(ROOT / "data/codewords.csv"))


def test_net_stable_ids_packed_paths_and_support():
    summary = json.loads((ENGINE / "net-summary.json").read_bytes())
    assert summary["revision"] == "eef17dc023732c8897193345d1c3e89f56a3a21f"
    assert (summary["vaults"], summary["processes"]) == (3, 9)
    addresses = rows(ENGINE / "net-addresses.csv")
    events = rows(ENGINE / "net-cases.csv")
    words = [w for a in (0, 3) for w in sorted(a ^ m for m in MASKS)[:8]]
    stages = {"empty": ("seed", ""), "single": ("seed", "trialA"),
              "repeated": ("seed", "trialA"), "distinct": ("seed", "trialA trialB"),
              "reopened": ("reopen", "trialA trialB"), "withdrawn": ("reopen", "trialA"),
              "reopenedAfterWithdrawal": ("confirm", "trialA")}
    assert len(addresses) == 48 and len(events) == 7 * (17 + 17 + 3)
    for arm in ARMS:
        groups = defaultdict(list)
        for i, word in enumerate(words):
            vertex = min(word ^ m for m in MASKS) if arm == "orbit" else word
            groups[f"signal{vertex}"].append(f"case{i:02d}")
        cited = [r for r in addresses if r["arm"] == arm]
        assert [r["id"] for r in cited] == [f"case{i:02d}" for i in range(16)]
        for i, row in enumerate(cited):
            packed = bytes.fromhex(row["packed"])
            assert packed[:2] == bytes([1, 1]) and packed[4:] == bytes([255])
            vertex = int(row["vertex"])
            assert int.from_bytes(packed[2:4], "big") == vertex << 7
            assert row["context"] == "13" and row["source"] == f"synthetic/{i:02d}"
            assert row["id"] in groups[f"signal{vertex}"] == row["occupants"].split()
        cases = [r for r in events if r["arm"] == arm]
        assert Counter((r["stage"], r["cue"]) for r in cases) == Counter(
            product(stages, [*groups, "unseen999"]))
        totals = Counter()
        for row in cases:
            step, origins = stages[row["stage"]]
            ids = groups.get(row["cue"], [])
            assert row["process"] == step and row["origins"] == (origins if ids else "")
            qualified = ids if len(origins.split()) == 2 else []
            assert int(row["qualified"]) == len(qualified)
            hit = qualified[0] if len(qualified) == 1 else ""
            assert row["ids"] == hit
            assert row["sources"] == ("synthetic/" + hit[4:] if hit else "")
            totals[row["stage"]] += bool(hit)
        report = summary["arms"][arm]
        assert report["returned_ids"] == dict(totals)
        assert report["wrong_context_empty"] == report["absent_id_empty"] == 16


@pytest.mark.parametrize("rule", ("through", "joined"))
def test_ame_candidates_reversal_and_verified_ids(rule):
    summary = json.loads((ENGINE / "ame-summary.json").read_bytes())
    assert summary["revision"] == "0deebd82061947b55558c1fc186eedd633a9dd16"
    desc = {r["id"]: r for r in rows(STUDY / "memory/memory-keys.csv") if r["rule"] == rule}
    records = defaultdict(list)
    queries, keys, orbits = {}, {}, {}
    for r in rows(STUDY / "memory/addresses.csv"):
        if r["rule"] != rule:
            continue
        uid = r["id"]
        d = desc[uid]
        fields = (("loop", "fork", "rails").index(d["family"]), int(d["pattern"], 2))
        words = [v * 2 + v.bit_count() % 2 for v in fields]
        keys[uid] = ".".join(f"{w:09b}" for w in words)
        orbits[uid] = ".".join(f"{min(w ^ m for m in MASKS):09b}" for w in words)
        assert keys[uid] == r["key"]
        if r["kind"] == "record":
            records[(d["family"], d["incidence"])].append(uid)
        else:
            queries[uid] = r["expected"].split()
    assert len(records) == 95 and all(len(ids) == 2 for ids in records.values())
    cases = [r for r in rows(ENGINE / "ame-cases.csv") if r["rule"] == rule]
    assert len(queries) == 118 and Counter((r["arm"], r["query"]) for r in cases) == Counter(
        product(ARMS, queries))
    for arm in ARMS:
        index = orbits if arm == "orbit" else keys
        buckets = defaultdict(list)
        for uid in sorted(uid for pair in records.values() for uid in pair):
            buckets[index[uid]].append(uid)
        totals = Counter()
        for r in (c for c in cases if c["arm"] == arm):
            uid = r["query"]
            truth = records.get((desc[uid]["family"], desc[uid]["incidence"]), [])
            assert r["expected"].split() == queries[uid] == truth == r["verified"].split()
            hits = buckets[index[uid]]
            assert r["key"] == index[uid] and r["native"].split() == hits
            assert r["scores"].split() == ["60"] * len(hits)
            assert r["reversed_first"] == (hits[-1] if hits else "")
            assert set(truth) <= set(hits)
            totals.update(queries=1, ids=len(hits), true_ids=len(truth), exact=hits == truth,
                          extra_ids=len(hits)-len(truth), empty_expected=not truth,
                          unsupported_nonempty=not truth and bool(hits), ties=len(hits) > 1,
                          first_changed=len(hits) > 1, verified_exact=1)
        assert dict(totals) == summary["arms"][rule][arm]
