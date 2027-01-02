"""Exact partition counterexamples and direct small randomization distributions."""
from collections import Counter
from itertools import combinations, permutations

import pytest

from tools.runic import arg08


def sample():
    groups = [[f"{i}-{n}" for n in range(8)] for i in range(3)]
    states = {key: f"{x:09b}" for group, a in zip(groups, (0, 3, 5))
              for key, x in zip(group, sorted(arg08.translate(a)))}
    return groups, states


def test_stage_1():
    g, states = sample()
    g[0][0] = None
    result = arg08.analyze(g, states)
    assert result["status"] == "unresolved" and result["groups"][0]["missing_positions"] == [1]
    assert result["partial"]["N"] == 77
    g[0][0] = g[1][0]
    with pytest.raises(ValueError, match="repeated"):
        arg08.analyze(g, states)
    with pytest.raises(ValueError, match="three groups"):
        arg08.analyze(g[:2], states)


def test_stage_2():
    assert Counter(w.bit_count() for w in arg08.K) == {0: 1, 4: 7}
    for a in range(512):
        orbit = arg08.translate(a)
        assert {w & 3 for w in orbit} == {a & 3}
        assert all(arg08.translate(b) == orbit for b in orbit)
    assert 0b000001100 not in arg08.K


def test_stage_3():
    g, states = sample()
    assert arg08.analyze(g, states)["status"] == "exact"
    states[g[0][0]] = states[g[0][1]]
    assert arg08.analyze(g, states)["groups"][0]["collisions"]
    states[g[0][0]] = "000001100"
    states[g[0][-1]] = None
    result = arg08.analyze(g, states)
    assert result["status"] == "refuted" and result["groups"][0]["incompatible"]
    g, states = sample()
    for a, b in zip(g[0], g[1]):
        states[a] = states[b]
    assert arg08.analyze(g, states)["repeated_translates"] == [dict(groups=[1, 2], representative="000000011")]


def test_stage_4():
    g, states = sample()
    perfect = arg08.analyze(g, states)["partial"]
    assert perfect["N"] == perfect["S"] == 84
    assert perfect["assignments"] == 9465511770 and perfect["ties"] == 6
    assert perfect["upper_tail"] == "1/1577585295"
    zero = arg08.analyze(g, {k: "000000000" for k in states})["partial"]
    assert zero["S"] == 0 and zero["histogram"] == {"0": 9465511770}
    empty = arg08.analyze(g, {k: None for k in states})["partial"]
    assert empty["N"] == 0 and empty["upper_tail"] is None


def test_stage_5():
    # Enumerate all 6! permutations with equal words at two distinct identities.
    g, states = sample()
    states[g[0][0]] = states[g[0][1]]
    for group, n in zip(g, [3, 2, 1]):
        for key in group[n:]:
            states[key] = None
    counts = Counter()
    for p in permutations([int(w, 2) for w in states.values() if w]):
        counts[sum((x ^ y) in arg08.K-{0} for b in (p[:3], p[3:5], p[5:]) for x, y in combinations(b, 2))] += 1
    result = arg08.analyze(g, states)
    assert result["partial"]["histogram"] == {str(k): n//12 for k, n in counts.items()}
    g[0].reverse()
    assert arg08.analyze(g, states)["input_sha256"] != result["input_sha256"]
