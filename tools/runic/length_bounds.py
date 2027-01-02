"""Exact mixed inequalities for the three earlier Kylver score collisions."""
from fractions import Fraction as Q
from itertools import combinations, permutations
from math import gcd, isqrt, lcm

from .endpoint_model import vertices
from .position_contrast import _certificate
from .position_limits import _cycles, _lower
from .shape_measures import _edges, _hull, _vector


def _sites(case):
    """Clear denominators and remove the common scale before choosing weights."""
    sites, edges = vertices(case)
    coordinates = [x for p, r in sites for x in (*p, r)]
    scale = lcm(*(v.denominator for v in coordinates))
    scale = Q(scale, gcd(*(int(v*scale) for v in coordinates)))
    points = [(int(x*scale), int(y*scale)) for (x, y), _ in sites]
    radii = [int(r*scale) for _, r in sites]
    if not all(radii):
        raise ValueError("this certificate needs positive radii")
    return points, radii, edges


def _diameters(points, radii):
    """Retain every pair that could realize the diameter."""
    pairs = list(combinations(range(len(points)), 2))
    squared = {ij: sum(x*x for x in _vector(*(points[i] for i in ij))) for ij in pairs}
    anchor = max(pairs, key=squared.get)
    low = isqrt(squared[anchor]) - sum(radii[i] for i in anchor)
    return anchor, [ij for ij in pairs if isqrt(squared[ij])+1+sum(radii[i] for i in ij) >= low]


def _matrix(points, edges, pair, cycle, h, k, upper):
    """An integer matrix majorizing the signed contrast, up to positive scale.

    Upper side tests L² - h A - k W² and lower side tests its negative.
    W is a chosen pair distance. A is signed double area along the cycle.
    """
    n = 2*len(points)
    a = [[Q(0)]*n for _ in range(n)]

    def square(edge, weight):
        for axis in (0, 1):
            i, j = (2*u+axis for u in edge)
            a[i][i] += weight
            a[j][j] += weight
            a[i][j] -= weight
            a[j][i] -= weight

    sign = 1 if upper else -1
    square(pair, -sign*k)
    for i, j in _edges(cycle):
        # Symmetric off-diagonal entries each contribute twice.
        for x, y, value in ((2*i, 2*j+1, -sign*h), (2*i+1, 2*j, sign*h)):
            a[x][y] += Q(value, 2)
            a[y][x] += Q(value, 2)

    vectors = [_vector(points[i], points[j]) for i, j in edges]
    weights = [Q(1+isqrt(10000*(x*x+y*y)), 100) for x, y in vectors]
    if upper:
        # Weighted Cauchy gives an upper quadratic for the squared length sum.
        for edge, w in zip(edges, weights, strict=True):
            square(edge, sum(weights)/w)
    else:
        # Each recorded vector divided by its weight has norm at most one.
        # The squared sum of the projections minorizes the squared length sum.
        g = [Q(0)]*n
        for (i, j), v, w in zip(edges, vectors, weights, strict=True):
            for axis in (0, 1):
                g[2*i+axis] -= v[axis]/w
                g[2*j+axis] += v[axis]/w
        for i in range(n):
            for j in range(n):
                a[i][j] -= g[i]*g[j]
    factor = lcm(*(x.denominator for row in a for x in row))
    return [[int(x*factor) for x in row] for row in a]


def contrast(case, h, k, upper):
    """Certify R² − h H < k (upper) or R² − h H > k (lower)."""
    if h < 0 or k < 0:
        raise ValueError("nonnegative contrast coefficients required")
    points, radii, edges = _sites(case)
    anchor, pairs = _diameters(points, radii)
    if upper:
        # A signed triangle or quadrilateral always minorizes full hull area.
        cycle = tuple(points.index(p) for p in _hull(points))
        if len(cycle) not in (3, 4):
            raise ValueError("expected a triangular or quadrilateral inner cycle")
        pairs, cycles = [anchor], [cycle]
    else:
        positive = {t for t in permutations(range(len(points)), 3) if _lower(points, radii, t) > 0}
        if not positive:
            raise ValueError("no guaranteed noncollinear triple")
        cycles = list(_cycles(len(points), positive))
        if not cycles:
            raise ValueError("missing hull cycles")
    p = [x for point in points for x in point]
    for pair in pairs:
        for cycle in cycles:
            a = _matrix(points, edges, pair, cycle, h, k, upper)
            if not _certificate(a, p, radii):
                raise ValueError("unproved length contrast")
    return dict(sense="below" if upper else "above", pairs=pairs, cycles=cycles,
                inequalities=len(pairs)*len(cycles))


def quadrilateral(case, fork):
    """Check the hypotheses of the cross versus fork argument over all disks."""
    points, radii, edges = _sites(case)
    expected = [(0, 1), (0, 2), (0, 3)] if fork else [(0, 1), (2, 3)]
    if edges != expected or len(points) != 4:
        raise ValueError("wrong incidence for the cross or fork")
    _, pairs = _diameters(points, radii)
    if pairs != [(0, 1)]:
        raise ValueError("stem not certified as unique diameter")
    cycle = (0, 3, 1, 2)
    if not all(_lower(points, radii, t) > 0 for t in combinations(cycle, 3)):
        raise ValueError("convex order not certified")
    return dict(shape="fork" if fork else "cross", edges=edges, diameter=pairs[0], ccw=cycle)
