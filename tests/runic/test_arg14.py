from collections import Counter
from copy import deepcopy

import pytest

from tools.runic import arg14


def test_committed_predictions_and_independent_score():
    packet, locked, revealed = [arg14.read(name) for name in ("masks", "forecasts", "answers")]
    result = arg14.evaluate(packet, locked, revealed)
    assert result["cases"] == result["ambiguous"] == 32
    assert set(Counter(tuple(v[1]) for v in packet["masks"].values()).values()) == {4}
    for method in ("clockwise", "nearest"):
        assert result["results"][method] == sum(
            v[method] == revealed["answers"][k] for k, v in locked["predictions"].items())
    changed = deepcopy(revealed)
    changed["answers"].pop("Q01")
    with pytest.raises(ValueError):
        arg14.evaluate(packet, locked, changed)
    locked["predictions"]["Q01"]["nearest"] = [[4, 0], [8, 0]]
    with pytest.raises(ValueError):
        arg14.evaluate(packet, locked, revealed)


def test_corrupt_and_leaking_masks():
    packet = arg14.read("masks")
    with pytest.raises(ValueError):
        arg14.forecast({**packet["masks"], "target": "Q02"})
    packet["masks"]["Q01"] = [[0, 0], [3, 3]]
    with pytest.raises(ValueError):
        arg14.forecast(packet["masks"])
    with pytest.raises(ValueError, match="outside"):
        arg14.create(arg14.CONTROLS/"invalid.json")
