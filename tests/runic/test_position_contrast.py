"""Checks of the signed contrasts and the close 07/24 separation."""
from fractions import Fraction as Q
from itertools import combinations, product

from tools.runic import position_contrast as contrast
from tools.runic.position_limits import bounds
from tools.runic.scale_geometry import cases


def test_positive_definiteness_requires_every_pivot():
    assert contrast._positive([[2, 1, -1], [1, 2, 1], [-1, 1, 3]])
    assert not contrast._positive([[2, 1, -1], [1, 2, 1], [-1, 1, 2]])
    assert not contrast._positive([[1, 2, 0], [2, 1, 0], [0, 0, -3]])


def test_form_matches_all_signed_ordered_sums_across_a_shared_vertex():
    points = [(1, 4), (9, 2), (3, 8), (-4, -3)]
    edges = [(0, 1), (1, 2), (3, 0)]
    p = [x for pair in points for x in pair]
    runs = [(points[j][0]-points[i][0], points[j][1]-points[i][1]) for i, j in edges]
    pairs = list(combinations(range(len(runs)), 2))
    d = 19321
    for weights in product((-1, 0, 1), repeat=6):
        signs = dict(zip(pairs, zip(weights[::2], weights[1::2]), strict=True))
        t = sum(x*x + y*y for x, y in runs)
        s = 0
        for (i, j), (a, b) in signs.items():
            (x, y), (u, v) = runs[i], runs[j]
            t += 2*a*(x*u + y*v)
            s += 2*b*(x*v - y*u)
        for upper in (True, False):
            matrix = contrast._form(len(p), edges, signs, d, upper)
            assert all(matrix[i][j] == matrix[j][i] for i, j in combinations(range(len(p)), 2))
            value = sum(x*c*y for x, row in zip(p, matrix) for c, y in zip(row, p))
            assert value == (1 if upper else -1)*((contrast._GRID-d)*s - d*t)


def test_unproved_sign_includes_both_choices():
    assert contrast._options(21, (10, 0), (0, 10), 1, 1) == (1, -1)
    assert contrast._options(-22, (10, 0), (0, 10), 1, 1) == (-1,)
    assert contrast._options(0, (10, 0), (0, 10), 1, 1) == (1, -1)


def test_close_separation_includes_every_07_reading():
    records = cases()[0]
    highs = [bounds(records[f"{reader}/G88-A-07"])["direction"][1] for reader in "ABCD"]
    low = bounds(records["E/G88-A-24"])["direction"][0]
    assert max(highs) == Q(22005, 65536)
    assert low == Q(22017, 65536)
    assert low - max(highs) == Q(3, 16384)
