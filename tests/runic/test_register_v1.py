"""Verify the archived register against the canonical ASH code and ARG-24."""

import csv
import hashlib
import io
import json
from collections import Counter
from itertools import combinations, product
from zipfile import ZipFile

from ash_model import code
from ash_model.bits import bits_to_int
from tools.runic.angles.sectors import vector
from tools.runic.geometry.arg21 import Graph
from tools.runic.geometry.arg24 import feature
from tools.runic.geometry.release import STUDIES
from tools.runic.junction_order import point

ROOT = STUDIES.parent / "register" / "v1"
ARCHIVE = ROOT / "ASH-Runic-Archive-v1.zip"


def table(name):
    with (ROOT / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def test_frozen_register_and_browsable_copies():
    assert hashlib.sha256(ARCHIVE.read_bytes()).hexdigest() == (
        "a866c069234343e72c166f06fc69c7b4dfb7040721a302f1a08ad276c1fd15f6"
    )
    with ZipFile(ARCHIVE) as archive:
        top = "ASH-Register-v1/"
        for line in archive.read(top + "SHA256SUMS").decode().splitlines():
            digest, name = line.split("  ")
            assert hashlib.sha256(archive.read(top + name)).hexdigest() == digest
        for path in ROOT.iterdir():
            if path.suffix in {".csv", ".json"}:
                archived = archive.read(top + "research/" + path.name)
                assert path.read_bytes() == archived.replace(b"\r\n", b"\n")
            elif path.suffix in {".png", ".pdf"} and path.name != "ASH-25-Fieldbook.pdf":
                assert path.read_bytes() == archive.read(top + path.name)
        with ZipFile(io.BytesIO(archive.read(top + "original/ASH-25-Experiment.zip"))) as inputs:
            assert inputs.read("ASH-25-Experiment/ASH-25-Fieldbook.pdf") == (
                ROOT / "ASH-25-Fieldbook.pdf"
            ).read_bytes()


def input_graph(lines, through):
    """Split the fixed complete strokes at exact contacts without changing their ends."""
    runs = [(point(a), point(b)) for a, b in lines]
    marks = [set(run) for run in runs]
    free = set()

    def det(a, b):
        return a[0] * b[1] - a[1] * b[0]

    for i, j in combinations(range(len(runs)), 2):
        a, b = runs[i]
        c, d = runs[j]
        u, v, w = vector(a, b), vector(c, d), vector(a, c)
        denom = det(u, v)
        if not denom:
            continue
        s, t = det(w, v) / denom, det(w, u) / denom
        if 0 <= s <= 1 and 0 <= t <= 1:
            p = (a[0] + s * u[0], a[1] + s * u[1])
            marks[i].add(p)
            marks[j].add(p)
            if through and 0 < s < 1 and 0 < t < 1:
                free.add(p)
    return Graph(tuple(tuple(sorted(run)) for run in marks), frozenset(free))


def test_register_against_geometry_and_translation_code():
    drawings = json.loads((ROOT / "drawings.json").read_bytes())
    rules = ("through", "joined")
    words = {
        (rule, k): feature(input_graph(v["coordinates"], rule == "through"))
        for rule in rules for k, v in drawings.items() if k.startswith("I")
    }
    for rule in rules:
        assert words[rule, "I25"] == words[rule, "I25R"]
    rows = table("occurrences.csv")
    assert len({r["event"] for r in rows}) == len(rows) == 850
    seen = set()
    for row in rows:
        rule, i, column = row["rule"], int(row["input_no"]), row["translation_no"]
        seen.add((rule, i, column))
        word = words[rule, f"I{i:02}"]
        assert row["input_word"] == word
        if column == "control":
            assert row["mask"] == "101010010"
            assert not code.is_codeword(tuple(map(int, row["mask"])))
            result = int(word, 2) ^ int(row["mask"], 2)
        else:
            assert row["message"] == f"{int(column):04b}"
            mask = code.encode(tuple(map(int, row["message"])))
            assert row["mask"] == "".join(map(str, mask))
            result = bits_to_int(code.translate(tuple(map(int, word)), mask))
        assert row["output_word"] == f"{result:09b}"
        assert row["state"] == f"S{result:03d}"
        for key in row["drawing_ids"].split():
            assert row["state"] in drawings[key]["states"].split()
    assert seen == set(product(rules, range(1, 26), [*map(str, range(16)), "control"]))


def test_register_open_set_and_repetitions():
    states = table("states.csv")
    assert Counter(r["category"] for r in states) == {
        "input both rules": 18, "input one rule": 1,
        "unassigned both": 173, "control only": 4,
    }
    unassigned = {r["state"] for r in states if r["category"] == "unassigned both"}
    refs = {r["id"] for r in table("case-index.csv")}
    assert len(refs) == 94
    hits = {r["drawing_id"][:4] for r in table("comparisons.csv") if r["reference"] in refs}
    assert unassigned & hits == {"S012", "S017", "S033", "S072"}
    assert {r["state"] for r in table("open-states.csv")} == unassigned - hits
    assert {r["state"] for r in table("repeated-geometry.csv")} == {"S033", "S085", "S192"}
