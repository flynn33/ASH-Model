"""Event lock precedes label scoring and preserves clusters and exclusions."""
from copy import deepcopy

import pytest

from tools.runic import arg09


def form(key="f", triple=(1, 2, 7)):
    return dict(object="a", form=key, segments=dict(zip("abc", triple)),
                contacts=[dict(id="j1", segments=list("abc"), alternatives=["junction"])])


def test_stage_1():
    forms = [form("x"), form("ambiguous"), form("two"), form("unmapped", (1, 2, None)), form("dup", (1, 2, 1))]
    forms[0]["contacts"][0]["alternatives"] = ["crossing"]
    forms[1]["contacts"][0]["alternatives"].append("crossing")
    forms[2]["contacts"][0]["segments"].pop()
    assert [e["reason"] for e in arg09.inventory(forms)] == [
        "crossing", "ambiguous contact", "arity", "unmapped segment", "repeated feature"]
    with pytest.raises(ValueError, match="mutable feature"):
        arg09.lock([form(triple=(1, 2, 8))])
    with pytest.raises(ValueError, match="duplicate"):
        arg09.lock([form(), form()])


def test_stage_2():
    forms = [dict(form(), contacts=[]), form("x", (1, 2, None))]
    lock = arg09.lock(forms)
    result = arg09.analyze(forms, lock)
    assert result["forms"][0]["contacts"] == 0
    assert result["pooled"]["status"] == "uninformative"
    assert result["pooled"]["exclusions"] == {"unmapped segment": 1}
    forms[1]["segments"]["c"] = 7
    with pytest.raises(ValueError, match="lock"):
        arg09.analyze(forms, lock)


def test_stage_3():
    forms = [form(str(i)) for i in range(7)]
    result = arg09.analyze(forms, arg09.lock(forms))
    assert result["pooled"]["S"] == 7 and result["pooled"]["distinct_lines"] == 1
    assert result["pooled"]["covered_pairs"] == 3 and result["pooled"]["ties"] == 1008
    assert result["distinct_per_object"]["S"] == 1
    triples = [(1, 2, 7), (1, 3, 6), (1, 4, 5), (2, 3, 5), (2, 4, 6), (3, 4, 7), (5, 6, 7)]
    forms = [form(str(i), t) for i, t in enumerate(triples)]
    seven = arg09.analyze(forms, arg09.lock(forms))["pooled"]
    assert seven["distinct_lines"] == 7 and seven["covered_pairs"] == 21
    assert seven["upper_tail"] == "1/30" and not seven["missing_pairs"]


def test_stage_4():
    forms = [form("a"), form("b"), dict(form(), object="b"), dict(form(), object="c", contacts=[])]
    result = arg09.analyze(forms, arg09.lock(forms))
    assert result["pooled"]["N"] == 3 and result["distinct_per_object"]["N"] == 2
    assert {k: v["N"] for k, v in result["objects"].items()} == {"a": 2, "b": 1, "c": 0}


def test_stage_5():
    forms = arg09.control_forms()
    original = deepcopy(forms)
    lock = arg09.lock(forms)
    report = arg09.analyze(forms, lock)
    assert forms == original
    assert report["pooled"]["histogram"] == {"7": 5040}
    assert report["pooled"]["S"] == 7 and report["pooled"]["N"] == 35
    forms[0]["form"] = "altered"
    with pytest.raises(ValueError, match="lock"):
        arg09.analyze(forms, lock)
