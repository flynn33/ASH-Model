"""Check saved C++ traces using integer arithmetic and untouched register events."""
from collections import Counter
import csv
from itertools import product
import json

from ash_model import code
from tools.runic.geometry.release import STUDIES
from tools.runic.language import check

DATA = STUDIES / "ARG-27-31/execution"
VALID = {v for v in range(512) if v.bit_count() % 2 == 0}
MASKS = {int("".join(map(str, m)), 2): int("".join(map(str, c)), 2)
         for m, c in code.MESSAGE_CODEWORD_PAIRS}


def rows(path):
    with path.open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def test_all_words_masks_and_actions():
    cases = rows(DATA / "language-words.csv")
    assert [int(r["word"], 2) for r in cases] == list(range(512))
    for w, r in enumerate(cases):
        assert (r["as_state"] == r["word"]) if w in VALID else r["as_state"].startswith("ERROR ")
        message = code.message_for(tuple(map(int, r["word"]))) if w in MASKS.values() else None
        if message is None:
            assert r["as_operation"].startswith("ERROR ")
        else:
            assert r["as_operation"] == "000000000 " + "".join(map(str, message)) + ">" + r["word"]
    cases = rows(DATA / "translations.csv")
    assert len(cases) == 4096
    assert {(int(r["start"], 2), int(r["message"], 2), int(r["final"], 2)) for r in cases} == {
        (s, m, s ^ c) for s in VALID for m, c in MASKS.items()}
    stats = json.loads((DATA / "language-summary.json").read_bytes())
    assert stats["rendered"] == len(VALID) and len(stats["rejections"]) == 20


def test_every_register_event():
    original = rows(STUDIES.parent / "register/v1/occurrences.csv")
    events = rows(DATA / "register-traces.csv")
    assert len(original) == 850 and len(events) == 800
    assert [(r["event"], r["rule"], r["source"], r["trace"]) for r in events] == [
        (r["event"], r["rule"], r["input"], r["input_word"]+" "+r["message"]+">"+r["output_word"])
        for r in original if r["translation_no"] != "control"]


def test_pair_accounting_and_recursive_tree():
    pairs = rows(DATA / "pairs.csv")
    assert len(pairs) == len(VALID) and {int(r["start"], 2) for r in pairs} == VALID
    for r in pairs:
        s = int(r["start"], 2)
        traces = {(s ^ a, s ^ a ^ b) for a, b in product(MASKS.values(), repeat=2)}
        assert int(r["endpoints"]) == len({end for _, end in traces}) == 16
        assert int(r["pairs"]) == int(r["traces"]) == int(r["inverse_returns"]) == len(traces)
        assert int(r["changed_on_swap"]) == sum(x != y for x, y in product(MASKS, repeat=2))
    branches = rows(DATA / "branches.csv")
    assert len(branches) == len({r["trace"] for r in branches}) == 81
    assert {r["path"] for r in branches} == {"".join(p) for p in product("0+-", repeat=4)}
    for r in branches:
        trace = r["trace"].split()
        assert trace[0] == "000000000" and len(trace) == 5
        message = 0
        for symbol, step, plus, minus in zip(r["path"], trace[1:], (8, 4, 2, 1), (4, 2, 1, 8), strict=True):
            action = {"0": 0, "+": plus, "-": minus}[symbol]
            message ^= action
            assert step == f"{action:04b}>{MASKS[message]:09b}"
        assert int(r["message"], 2) == message
    summary = json.loads((DATA / "composition-summary.json").read_bytes())
    assert summary["multiplicities"] == Counter(r["message"] for r in branches)
    assert (summary["pairs"], summary["reversed_traces_differ"]) == (65536, 61440)
    assert [r["depth"] for r in summary["depths"]] == list(range(1, 17))


def test_study_fingerprints():
    check.verify_manifest()
