from copy import deepcopy
import pytest
from tools.runic import arg07


def test_cube_and_inverse_replay():
    for d in (8, 9, 10):
        fit = arg07.fit(arg07.CALIBRATION, d)
        edges = list(arg07.cube_edges(d))
        assert len({(u, v) for u, v, _ in edges}) == d*2**(d-1)
        for u, v, j in edges:
            assert (u ^ v).bit_count() == 1 and u < v
            a, b = arg07.project(fit, u), arg07.project(fit, v)
            assert tuple(y-x for x, y in zip(a, b)) == arg07.CALIBRATION[j]
        for k, case in arg07.targets().items():
            r = arg07.reconstruct(fit, case)
            assert r["trials"] <= 720
            actual = [(arg07.project(fit, u), arg07.project(fit, v)) for u, v in r["cube_edges"]]
            assert actual == r["segments"]
            if k <= "S24":
                assert actual == case and r["loss"] == 0


def test_degenerate_and_exhausted():
    example = arg07.targets()["S22"]
    fit = arg07.fit(arg07.CALIBRATION, 10)
    assert arg07.reconstruct(fit, example, budget=719)["unmatched"] == 3
    assert arg07.reconstruct(fit, example*2)["failure"] == "coincident tips"
    invalid = deepcopy(fit)
    invalid["matrix"][0] = (0,)*10
    with pytest.raises(ValueError):
        arg07.reconstruct(invalid, example)
    with pytest.raises(ValueError):
        arg07.fit([(0, 0)]*10, 10)
