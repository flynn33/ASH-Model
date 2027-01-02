from collections import Counter
import json
import pytest
from tools.runic.geometry import arg21 as a
from tools.runic.geometry.release import STUDIES, release


def test_all_contact_choices_and_links():
    graphs = a.drawings()
    assert Counter(None if g is None else len(a.links(g)) for g in graphs.values()) == {
        None: 7, 0: 12, 1: 2, 4: 3}
    assert [a.links(g)[-1]["switch"] for k, g in graphs.items() if "A-24" in k] == [
        [True, False], [True, True]]
    assert len(a.earlier()) == 16


def test_relative_tilt_and_perpendicular():
    assert a.decision(a.bar(2, 2), a.bar(2, 3)) == dict(
        reason="compared", relative=1, local=1, linked=0, full=0, similar=0)
    assert a.decision(a.bar(2, 4), a.bar(3, 4))["similar"]
    assert a.links(a.bar(4, 0))[0]["observations"][0]["perpendicular"] == [True, False]


def test_malformed_incidence():
    with pytest.raises(ValueError):
        a.Graph((((0, 0), (0, 0)),))
    with pytest.raises(ValueError, match="overlapping"):
        a.Graph((((0, 0), (1, 0)), ((0, 0), (2, 0))))
    with pytest.raises(ValueError, match="crossing"):
        a.Graph((((0, 0), (1, 0)),), frozenset({(0, 0)}))


def test_published_release():
    files = release(21, a.build)
    assert all((STUDIES/"ARG-21"/name).read_bytes() == content.encode() for name, content in files.items())
    assert len(json.loads(files["linked-turns.json"])) == 24
