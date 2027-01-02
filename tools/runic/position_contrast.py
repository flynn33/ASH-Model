"""Exact quadratic certificates for direction spread on closed endpoint disks."""
from fractions import Fraction
from itertools import combinations, product
from math import isqrt, lcm

from .shape_measures import _det, _vector

_GRID = 1 << 16


def _dot(a, b):
    return sum(x*y for x, y in zip(a, b, strict=True))


def _positive(matrix):
    """Sylvester's criterion by fraction-free elimination on the upper triangle."""
    previous = 1
    for k, row in enumerate(matrix):
        pivot = row[k]
        if pivot <= 0:
            return False
        for i in range(k+1, len(matrix)):
            target = matrix[i]
            for j in range(i, len(matrix)):
                target[j] = (pivot*target[j] - row[i]*row[j]) // previous
        previous = pivot
    return True


def _multipliers(gradient, radii, factor):
    # Trial only. Estimate a positive multiplier per disk from the gradient.
    return [1 + isqrt(gradient[2*i]**2 + gradient[2*i+1]**2)//(factor*r)
            for i, r in enumerate(radii)]


def _certificate(a, p, radii):
    """Prove (p+e)' A (p+e) < 0 for every |e_i| <= r_i.

    Evaluated on (e,1), the matrix below gives the negative of this
    quadratic plus sum lambda_i (|e_i|²-r_i²). Positive definiteness is
    sufficient. No convergence or optimality of the multipliers is assumed.
    """
    g = [_dot(row, p) for row in a]
    initial = _multipliers(g, radii, 1)
    factor = lcm(*initial)
    shifted = [factor*x + y*(factor//initial[i//2]) for i, (x, y) in enumerate(zip(p, g, strict=True))]
    weights = _multipliers([_dot(row, shifted) for row in a], radii, factor)
    constant = -_dot(p, g) - sum(w*r*r for w, r in zip(weights, radii, strict=True))
    if constant <= 0:
        return False
    matrix = [[-x for x in row] + [-g[i]] for i, row in enumerate(a)]
    for i, row in enumerate(matrix):
        row[i] += weights[i//2]
    matrix.append([-x for x in g] + [constant])
    return _positive(matrix)


def _form(n, edges, signs, d, upper):
    """Signed ordered-pair contrast (1-d)S - dT, negated for lower bounds."""
    a = [[0]*n for _ in range(n)]
    dot, cross = (-d, _GRID-d) if upper else (d, d-_GRID)
    # Self dots are nonnegative. Self determinants vanish.
    for i, j in edges:
        for axis in (0, 1):
            u, v = 2*i+axis, 2*j+axis
            a[u][u] += dot
            a[v][v] += dot
            a[u][v] -= dot
            a[v][u] -= dot
    for (i, j), (t, s) in signs.items():
        for l, r in product((0, 1), repeat=2):
            u, v = 2*edges[i][l], 2*edges[j][r]
            k = 1 if l == r else -1
            for x, y, w in ((u, v, t*dot), (u+1, v+1, t*dot),
                            (u, v+1, s*cross), (u+1, v, -s*cross)):
                a[x][y] += k*w
                a[y][x] += k*w
    return a


def _options(value, x, y, r, s):
    """Fix a sign only if |value| > r*s + r*|y| + s*|x| by two squarings."""
    u, v = r*r*_dot(y, y), s*s*_dot(x, x)
    m = abs(value) - r*s
    gap = m*m - u - v
    sign = 1 if value >= 0 else -1
    if m > 0 and gap > 0 and gap*gap > 4*u*v:
        return (sign,)
    return sign, -sign


def _limit(p, radii, edges, signs, upper):
    # S and T are maxima of signed sums. Enumerate signs on the positive
    # side of each contrast. On the subtracted side, a single signed sum
    # suffices as a lower bound, even with some terms omitted.
    # Each entry lists dot signs first, then determinant signs.
    positive, negative = (1, 0) if upper else (0, 1)
    choices = [pair[positive] for pair in signs.values()]
    minor = {key: pair[negative][0] for key, pair in signs.items()}
    omissions = [None] + [(i, j) for (i, j), pair in signs.items()
                          if len(pair[negative]) == 2 and set(edges[i]) & set(edges[j])]
    limit = 0 if upper else _GRID//2
    for branch in product(*choices):
        def proved(d):
            for omit in omissions:
                terms = {}
                for key, s in zip(signs, branch, strict=True):
                    t = 0 if key == omit else minor[key]
                    terms[key] = (t, s) if upper else (s, t)
                if _certificate(_form(len(p), edges, terms, d, upper), p, radii):
                    return True
            return False

        # A weaker bound retains every previous branch. Fall back to
        # the universal interval [0,1/2] if a certificate is unavailable.
        if proved(limit):
            continue
        lo, hi = (limit, _GRID//2) if upper else (0, limit)
        while lo+1 < hi:
            d = (lo+hi)//2
            if proved(d) == upper:
                hi = d
            else:
                lo = d
        limit = hi if upper else lo
        if limit == (_GRID//2 if upper else 0):
            break
    return Fraction(limit, _GRID)


def bounds(points, radii, edges):
    """Enclose D on integral centers and radii after clearing denominators."""
    if not all(radii):
        return Fraction(0), Fraction(1, 2)
    vectors = [_vector(points[i], points[j]) for i, j in edges]
    errors = [radii[i]+radii[j] for i, j in edges]
    signs = {}
    for i, j in combinations(range(len(edges)), 2):
        x, y = vectors[i], vectors[j]
        signs[i, j] = tuple(_options(f(x, y), x, y, errors[i], errors[j])
                            for f in (_dot, _det))
    p = [x for point in points for x in point]
    return tuple(_limit(p, radii, edges, signs, upper) for upper in (False, True))
