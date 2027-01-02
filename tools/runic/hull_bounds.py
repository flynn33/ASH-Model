"""Rational enclosures of twice the convex hull area divided by diameter squared."""
from fractions import Fraction
from itertools import combinations

from .endpoint_model import sqrt_up, vertices
from .shape_measures import _det, _edges, _hull, _vector, measure


def _squared(a, b):
    x, y = _vector(a, b)
    return x*x + y*y


def _diameter_squared(points, length):
    low = high = Fraction(0)
    for (a, ra), (b, rb) in combinations(points, 2):
        m, r = _squared(a, b), ra + rb
        # Expand (sqrt(m) +/- r)^2. An upper root bound works in both signs.
        error = 2*r*length[a, b]
        high = max(high, m + r*r + error)
        if m > r*r:
            low = max(low, m + r*r - error)
    return low, high


def _inner_area(hull, points, length):
    """Bound double area from below without assuming a fixed hull or cyclic order."""
    # One actual vertex at each chosen center suffices. Pick its tightest disk.
    radius = {}
    for p, r in points:
        radius[p] = min(radius.get(p, r), r)

    def signed_lower(poly):
        # Shoelace expansion. Collect both linear contributions for each error
        # before applying Cauchy-Schwarz, then bound each adjacent error product.
        return sum(_det(p, q) - radius[p]*(length[poly[i-1], q] + radius[q])
                   for i, (p, q) in enumerate(_edges(poly)))

    # Every ordered triple staying strictly positive certifies convex order
    # for that subset. Other points may enter or leave the enclosing hull.
    stable = {tri for tri in combinations(hull, 3) if signed_lower(tri) > 0}
    low = Fraction(0)
    for n in range(3, len(hull)+1):
        for poly in combinations(hull, n):
            if all(tri in stable for tri in combinations(poly, 3)):
                low = max(low, signed_lower(poly))
    return low


def _outer_area(hull, points, length, radius):
    """Bound double area from above by covering the part outside the nominal hull."""
    # The displaced hull lies within radius of the nominal one. Points whose
    # nearest projection is a vertex lie in sectors totaling at most pi*radius².
    extra = Fraction(22, 7)*radius**2
    for a, b in _edges(hull):
        # For projection onto the open edge, multiply its length by the maximum
        # outward distance of any disk from the supporting line. A segment hull
        # has two opposite edges and two semicircular end caps.
        edge = _vector(a, b)
        extra += max(_det(_vector(a, p), edge) + r*length[a, b] for p, r in points)
    return sum(_det(a, b) for a, b in _edges(hull)) + 2*extra


def bounds(case):
    """Enclose H for all nondegenerate placements under the declared support model."""
    points, _ = vertices(case)
    if len(points) == 2:
        return Fraction(0), Fraction(0)
    radius = max(r for _, r in points)
    if not radius:
        h = measure(case["geometry"])["hull"]
        return h, h

    centers = set(p for p, _ in points)
    hull = _hull(centers)
    length = {(a, b): sqrt_up(_squared(a, b), radius) for a in centers for b in centers}
    small, large = _diameter_squared(points, length)
    low = _inner_area(hull, points, length) / large
    # Both spans are at most the diameter. This box bound also handles disks
    # admitting a collapsed configuration, where the ratio itself is undefined.
    high = Fraction(2)
    if small:
        high = min(high, _outer_area(hull, points, length, radius) / small)
    return low, high
