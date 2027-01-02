"""ARG-26. Check the reachable difference supports independently of trial counts."""
import csv
import json
from collections import Counter
from fractions import Fraction
from io import StringIO

import pytest

from ash_model import code
from tools.runic.applications.common import contact_bit, graph
from tools.runic.applications.operations import REGISTER, feature, run


def test_contacts_are_exact_and_unsupported_geometry_is_rejected():
    lines = [((0, 0), (1, 2)), ((0, 1), (1, 0))]
    p = (Fraction(1, 3), Fraction(2, 3))
    assert graph(lines, True).free == {p}
    assert len(graph(lines, False).rays[p]) == 4
    with pytest.raises(ValueError, match="overlap"):
        graph([((0, 0), (3, 0)), ((2, 0), (4, 0))], True)
    with pytest.raises(ValueError, match="zero length"):
        graph([((0, 1), (0, 1))], False)
    drawings = json.loads((REGISTER / "drawings.json").read_bytes())
    for through in (False, True):
        a, b = [graph(drawings[key]["coordinates"], through) for key in ("I25", "I25R")]
        assert (feature(a), contact_bit(a)) == (feature(b), contact_bit(b))


def test_allowed_masks_for_each_edit_class():
    # Solve Hx=0 by syndrome, independently of the message lookup.
    def allowed(indices):
        return {f"{w:09b}" for w in range(1, 512)
                if {i for i, b in enumerate(f"{w:09b}", 1) if b == "1"} <= indices
                and not any(code.syndrome(tuple(map(int, f"{w:09b}"))))}
    assert allowed({1, 2, 3, 9}) == set()
    assert allowed({8, 9}) == set()
    assert allowed({1, 2, 3, 7, 8, 9}) == {"110000101"}
    assert code.encode((1, 0, 1, 1)) == tuple(map(int, "110000101"))


def test_connector_condition_also_works_from_a_nonzero_state():
    # Supplementary witness. The vertical arm contributes a right angle and a T.
    lines = [((0, 0), (1, -2)), ((6, 0), (7, -1)), ((3, 5), (4, 5)), ((3.5, 5), (3.5, 6))]
    for through in (False, True):
        first = feature(graph(lines, through))
        last = feature(graph(lines + [((0, 0), (6, 0))], through))
        assert (first, last) == ("001100000", "111100101")
        assert int(first, 2) ^ int(last, 2) == 0b110000101


def test_physical_edits_and_register_collisions():
    files = run()
    edits = list(csv.DictReader(StringIO(files["operations.csv"])))
    assert len(edits) == 6990
    for row in edits:
        if row["status"] == "excluded":
            assert row["reason"] and not row["after"] and row["operation"] == "connect"
            continue
        assert not row["reason"]
        diff = int(row["before"], 2) ^ int(row["after"], 2)
        assert f"{diff:09b}" == row["difference"]
        action = row["operation"]
        support = {i for i, b in enumerate(row["difference"], 1) if b == "1"}
        if action in {"stretch", "shear"}:
            assert support <= {1, 2, 3, 9}
        elif action == "connect":
            assert support <= {1, 2, 3, 7, 8, 9}
        elif action == "switch":
            assert support <= {8, 9}
        else:
            assert diff == 0
        assert bool(row["message"]) == (not any(code.syndrome(tuple(map(int, row["difference"])))))
    for rule in ("through", "joined"):
        hits = [r for r in edits if r["rule"] == rule and r["status"] == "nonzero"]
        assert len(hits) == 22 and len({r["source"] for r in hits}) == 19
        assert {(r["before"], r["after"], r["message"]) for r in hits} == {
            ("000000000", "110000101", "1011")}
        register = [r for r in edits if r["rule"] == rule and r["source"].startswith("I")]
        assert Counter(r["status"] for r in register) == dict(unchanged=95, outside=62, excluded=28)
        shared = [r for r in csv.DictReader(StringIO(files["collisions.csv"])) if r["rule"] == rule]
        assert len(shared) == (7 if rule == "through" else 6)
        assert [(r["a"], r["b"]) for r in shared if r["contact_separates"] == "True"] == [
            ("Fehu", "Hagalaz")]
        assert sum(r["count_separates"] == "True" for r in shared) == 4
