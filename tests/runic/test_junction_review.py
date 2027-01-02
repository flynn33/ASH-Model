"""Replay the ARG-01 label screen and test necessary conditions on invented cases."""
from collections import Counter
import json

import pytest

from tools.runic.junction_review import audit, screen
from tools.runic.scale_geometry import DATA, cases


def test_published_contact_inventory():
    result = audit()
    assert result == json.loads((DATA / "junction-review.json").read_text(encoding="utf-8"))
    records, digests = cases()
    readings = [case for case in records.values() if case["radii"]]
    source_names = {case["source"] for case in readings}
    assert result["inputs_sha256"] == {name: digests[name] for name in source_names}
    assert set(result["readers"]) == set("ABCDEFGHIJKL")
    assert result["totals"] == dict(readings=len(readings), crossing_only=0, junction_only=93, both=42)
    assert len(readings) == 52
    labels = Counter(tuple(sorted(c["alternatives"])) for case in readings
                     for c in case["geometry"]["contacts"])
    assert labels == {("junction",): 93, ("crossing", "junction"): 42}
    assert result["require_path_review"] == []


def example(*decisions, form="test", digest="0"*64):
    geometry = dict(segments=[dict(id="a"), dict(id="b")],
                    contacts=[dict(segments=["a", "b"], alternatives=d) for d in decisions])
    return dict(cases=[dict(form_id=form, sha256=digest, geometry=geometry)])


def test_candidates_need_path_review_even_across_packets():
    # The index identifies a decision in its own submission. It cannot match paths.
    packets = {"one": {"R": example(["junction"], ["crossing"])},
               "two": {"readers": {"S": example(["junction"], ["junction", "crossing"])}}}
    assert screen(packets)["require_path_review"] == [
        dict(form_id="test", crop_sha256="0"*64,
             crossing=dict(reader="R", contact=2), junction=dict(reader="S", contact=1))]


@pytest.mark.parametrize("other", [
    example(["junction"], digest="1"*64), example(["junction"], form="elsewhere"),
    example(["crossing"]), example(["crossing", "junction"]), example(),
])
def test_does_not_infer_opposition(other):
    packets = {"one": {"R": example(["crossing"]), "S": other}}
    assert not screen(packets)["require_path_review"]


@pytest.mark.parametrize("packets", [
    {}, {"one": {"readers": {}}}, {"one": {"R": dict(cases=[])}},
    {"one": {"R": example(digest=None)}}, {"one": {"R": example(digest="z"*64)}},
    {"one": {"R": example(["unknown"])}}, {"one": {"R": example(["junction", "junction"])}},
    {"one": {"R": example()}, "two": {"R": example()}},
    {"one": {"R": dict(cases=example()["cases"]*2)}},
])
def test_rejects_ambiguous_identity_and_invalid_data(packets):
    with pytest.raises(ValueError):
        screen(packets)
