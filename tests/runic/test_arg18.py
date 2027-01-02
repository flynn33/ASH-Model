"""Independent vertex assignments and regression checks for connected projections."""
from itertools import product

import pytest

from tools.runic import arg18


def by_vertices(case, shift):
    """Assign all labels first. Read signed directions from the resulting edges."""
    d = case.dimension
    answers = {}
    for others in product(range(2**d), repeat=len(case.points)-1):
        labels = tuple(format(i, f"0{d}b") for i in (0, *others))
        word = ""
        for u, v in case.edges:
            changes = [j for j in range(d) if labels[u][j] != labels[v][j]]
            if len(changes) != 1:
                break
            j, = changes
            word += ("abc" if labels[v][j] == "1" else "ABC")[j]
        else:
            locations = []
            for vertex in labels:
                a, b, c = map(int, vertex.ljust(3, "0"))
                locations.append((2*(a+c), 2*(b+c)))
            cost = sum((x-u)**2+(y-v)**2
                       for (x, y), (u, v) in zip(locations, case.points, strict=True))
            points = tuple((x+shift[0], y+shift[1]) for x, y in locations)
            answers[word] = (cost, points, labels)
    return answers


@pytest.mark.parametrize("case", arg18.DIAGRAMS, ids=lambda case: case.name)
def test_independent_binary_and_reverse(case):
    for shift in arg18.SHIFTS:
        expected = by_vertices(case, shift)
        for model in ("cube", "subset"):
            trials, actual = arg18.search(case, model, shift=shift)
            assert trials == (2*case.dimension)**len(case.edges)
            assert actual == expected
            chart = arg18.Dictionary(case.dimension)
            _, move, _, label = chart.method(model)
            for word, (_, _, labels) in actual.items():
                # Traverse the whole diagram backwards, including both arms of the diamond.
                states = {}
                for i in reversed(range(len(word))):
                    u, v = case.edges[i]
                    if v not in states:
                        states[v] = (int(labels[v], 2) if model == "cube" else
                                     frozenset(k for k, b in zip(chart.keys, labels[v]) if b == "1"))
                    states[u] = move(states[v], word[i].swapcase())
                    assert label(states[u]) == labels[u]


def test_fixtures_and_censoring():
    cycle, repeat, diamond, coincident, merged, tie = arg18.DIAGRAMS
    for case in (cycle, diamond, coincident):
        assert arg18.search(case, "cube", fixed=True)[1][case.fixed][0] == 0
    for case in (repeat, merged):
        assert arg18.search(case, "cube", fixed=True) == (1, {})
        assert arg18.search(case, "free", fixed=True)[1][case.fixed][0] == 0
    assert arg18.search(coincident, "cube")[1]["abc"][2][-2:] == ("110", "001")
    assert arg18.search(merged, "cube") == (216, {})
    assert arg18.search(merged, "cube", budget=215) == (215, None)
    assert arg18.search(tie, "cube", budget=1) == (1, None)
    assert {k: v[0] for k, v in arg18.search(tie, "cube")[1].items()} == {"a": 2, "b": 2}
    assert min((v[0], k) for k, v in arg18.search(repeat, "cube")[1].items()) == (8, "abB")
    with pytest.raises(ValueError, match="budget"):
        arg18.search(tie, "cube", budget=-1)
    with pytest.raises(ValueError, match="unlabelled"):
        arg18.search(tie, "cube", fixed=True)


def test_final_step():
    rows = arg18.completions()
    assert len(rows) == 8
    for row in rows:
        used = set(row["prefix"])
        unused = set("abc"[:row["d"]])-used
        assert set(row["cube"]) == unused | {c.upper() for c in used}
        assert len(row["free"]) == 2*row["d"]
        assert set(row["removed"]) == used | {c.upper() for c in unused}


def test_release_and_rejection(tmp_path, monkeypatch):
    arg18.check()
    (tmp_path/"paths.json").write_bytes((arg18.BASE/"paths.json").read_bytes())
    (tmp_path/"assignments.csv").write_bytes(b"")
    with pytest.raises(ValueError, match="assignments.csv"):
        arg18.check(tmp_path)
    monkeypatch.setitem(arg18.FROZEN, arg18.BASE/"protocol.md", "invalid")
    with pytest.raises(ValueError, match="protocol.md"):
        arg18.outputs()
