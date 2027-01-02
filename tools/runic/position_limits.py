"""Supplementary exact enclosures for the small Kylver position comparisons."""
from fractions import Fraction
from itertools import combinations, permutations
from math import isqrt, lcm

from . import direction_bounds, hull_bounds, position_contrast
from .endpoint_model import vertices
from .shape_measures import _edges, _hull, _vector

_GRID = 1 << 16


def _search(test, upper):
    """Only a proved inequality replaces a known endpoint, even if tests are loose."""
    lo, hi = 0, 2*_GRID if upper else _GRID
    while lo+1 < hi:
        m = (lo+hi)//2
        if test(m) == upper:
            hi = m
        else:
            lo = m
    return Fraction(hi if upper else lo, _GRID)


def _norm(x, y, unit):
    """Upper bound on _GRID times the Euclidean norm, in multiples of unit."""
    n = (x*x+y*y)*_GRID**2
    q = isqrt(n)//unit
    return (q + ((q*unit)**2 < n))*unit


def _support(grad, radii):
    unit = max(radii)
    return sum(r*_norm(x, y, unit) for (x, y), r in zip(grad, radii, strict=True))


def _area(points, cycle, pair, a):
    """Value and gradient of _GRID times signed double area minus a times distance²."""
    value = 0
    grad = [[0, 0] for _ in points]
    for i, j in _edges(cycle):
        x, y = points[i]
        u, v = points[j]
        value += _GRID*(x*v-y*u)
        grad[i][0] += _GRID*v
        grad[i][1] -= _GRID*u
        grad[j][0] -= _GRID*y
        grad[j][1] += _GRID*x
    if pair:
        i, j = pair
        for axis, dx in enumerate(_vector(points[i], points[j])):
            value -= a*dx*dx
            grad[i][axis] += 2*a*dx
            grad[j][axis] -= 2*a*dx
    return value, grad


def _lower(points, radii, cycle, pair=None, a=0):
    """Linear support plus absolute determinant and squared-distance remainders."""
    value, grad = _area(points, cycle, pair, a)
    value -= _GRID*sum(radii[i]*radii[j] for i, j in _edges(cycle))
    if pair:
        value -= a*(radii[pair[0]]+radii[pair[1]])**2
    return _GRID*value - _support(grad, radii)


def _upper(points, radii, cycle, pair, a):
    # Expand at p+s rather than p. Any s works. Choose it near the maximum
    # of the linear part on each disk, then clear all denominators exactly.
    _, initial = _area(points, cycle, pair, a)
    norms = [_norm(x, y, max(radii)) or 1 for x, y in initial]
    factor = lcm(*norms)
    shifts = [(x*r*_GRID*(factor//d), y*r*_GRID*(factor//d))
              for (x, y), r, d in zip(initial, radii, norms, strict=True)]
    centers = [(factor*x+u, factor*y+v) for (x, y), (u, v) in zip(points, shifts, strict=True)]
    scaled = [r*factor for r in radii]
    value, grad = _area(centers, cycle, pair, a)
    # The distance remainder is nonpositive. The signed area remainder
    # is at most sum |e_i-s_i|² over the cycle by twice AM-GM per edge.
    for i, (u, v) in enumerate(shifts):
        x, y = grad[i]
        value -= x*u+y*v
        if i in cycle:
            value += _GRID*(scaled[i]**2 + u*u + v*v)
            grad[i] = x-2*_GRID*u, y-2*_GRID*v
    return _GRID*value + _support(grad, scaled)


def _cycles(n, positive):
    # A counterclockwise hull edge must leave every site on or to its left.
    # Prune only if the reverse triangle is strictly positive on all disks.
    edges = {i: [j for j in range(n) if i != j and
                 not any((j, i, k) in positive for k in range(n))] for i in range(n)}

    def walk(path):
        if len(path) >= 3 and path[0] in edges[path[-1]]:
            yield path
        for j in edges[path[-1]]:
            if j > path[0] and j not in path:
                yield from walk(path + (j,))

    for i in range(n):
        yield from walk((i,))


def _hull_interval(points, radii):
    n = len(points)
    positive = {t for t in permutations(range(n), 3) if _lower(points, radii, t) > 0}
    if not positive:
        # A diameter-sized bounding square always gives H <= 2.
        return Fraction(0), Fraction(2)
    hull = tuple(points.index(p) for p in _hull(points))
    # Any signed triangle or quadrilateral is bounded above by the hull
    # double area. For larger polygons certify convex order by all triples.
    inside = [c for size in range(3, len(hull)+1) for c in combinations(hull, size)
              if size <= 4 or all(t in positive for t in combinations(c, 3))]
    pairs = list(combinations(range(n), 2))
    longest = max(pairs, key=lambda pair: sum(d*d for d in _vector(*(points[i] for i in pair))))

    def lower(a):
        return any(all(_lower(points, radii, c, pair, a) >= 0 for pair in pairs) for c in inside)

    def upper(a):
        # The true diameter dominates any one pair distance. Collinear
        # placements have zero area even if there is no polygon to test.
        return all(_upper(points, radii, c, longest, a) <= 0 for c in _cycles(n, positive))

    return _search(lower, False), _search(upper, True)


def bounds(case):
    """Intersect supplementary intervals with the baseline on supported runs."""
    d, h = direction_bounds.bounds(case), hull_bounds.bounds(case)
    sites, edges = vertices(case)
    # Limit combinatorial cycle and sign enumeration to the size of this
    # pilot. Larger cases retain the previously established enclosures.
    if len(edges) <= 6 and any(r for _, r in sites) and len(sites) >= 3:
        factor = lcm(*(v.denominator for p, r in sites for v in (*p, r)))
        points = [(int(x*factor), int(y*factor)) for (x, y), _ in sites]
        radii = [int(r*factor) for _, r in sites]
        lo, hi = _hull_interval(points, radii)
        h = max(h[0], lo), min(h[1], hi)
        lo, hi = position_contrast.bounds(points, radii, edges)
        d = max(d[0], lo), min(d[1], hi)
    if d[0] > d[1] or h[0] > h[1]:
        raise ValueError("incompatible geometric enclosures")
    return dict(direction=d, hull=h)
