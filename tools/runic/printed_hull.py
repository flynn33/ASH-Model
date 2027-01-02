"""Post hoc separation of the four printed position 17 hull ratios only."""
from itertools import combinations, permutations
from math import isqrt

from .endpoint_model import vertices
from .scale_geometry import cases
from .shape_measures import _det, _edges, _hull, _vector


def _cycles(n):
    """All ordered subsets of at least three sites, modulo cyclic shifts."""
    for size in range(3, n+1):
        for selection in combinations(range(n), size):
            for rest in permutations(selection[1:]):
                yield (selection[0], *rest)


def _bound(points, radii, cycle, pair, lower):
    """Bound 8 times signed double area minus 3 times squared pair distance."""
    gradient = [[0, 0] for _ in points]
    value = error = 0
    for i, j in _edges(cycle):
        a, b = points[i], points[j]
        value += 8*_det(a, b)
        gradient[i][0] += 8*b[1]
        gradient[i][1] -= 8*b[0]
        gradient[j][0] -= 8*a[1]
        gradient[j][1] += 8*a[0]
        error += 8*radii[i]*radii[j]  # Absolute determinant of the two errors.

    i, j = pair
    for axis, delta in enumerate(_vector(points[i], points[j])):
        value -= 3*delta**2
        gradient[i][axis] += 6*delta
        gradient[j][axis] -= 6*delta
    if lower:
        error += 3*(radii[i]+radii[j])**2  # Nonpositive remainder in the upper test.

    # Combine both linear contributions at each shared site before taking norms.
    for r, (x, y) in zip(radii, gradient, strict=True):
        squared = x*x + y*y
        root = isqrt(squared)
        error += r*(root + (root*root < squared))
    return value-error if lower else value+error


def _check(case, count):
    sites, _ = vertices(case)
    if len(sites) != count:
        raise ValueError("unexpected number of endpoint sites")
    if any(v.denominator != 1 for p, r in sites for v in (*p, r)):
        raise ValueError("expected integral drawing coordinates and radii")
    points = [(int(x), int(y)) for (x, y), _ in sites]
    radii = [int(r) for _, r in sites]
    pairs = list(combinations(range(len(sites)), 2))

    def squared(pair):
        i, j = pair
        return sum(v*v for v in _vector(points[i], points[j]))

    pair = max(pairs, key=squared)
    if squared(pair) <= (radii[pair[0]]+radii[pair[1]])**2:
        raise ValueError("cannot certify positive diameter")
    # Squared diagonal of an axis-aligned box containing every disk.
    diameter_squared_upper = sum((max(p[k]+r for p, r in sites)
                                  - min(p[k]-r for p, r in sites))**2 for k in (0, 1))
    if count > 4:  # The two Kylver drawings have five and six sites.
        # The displaced hull, if noncollinear, occurs in the list with positive
        # orientation. Its diameter is at least this particular pair distance.
        bounds = [_bound(points, radii, cycle, pair, False) for cycle in _cycles(len(sites))]
        if max(bounds) >= 0:
            raise ValueError("upper separation failed")
        return dict(limit="upper", bound=max(bounds), checks=len(bounds),
                    diameter_squared_upper=int(diameter_squared_upper))

    # For any four points in any order, their signed double area is at most
    # the hull double area. Split at a diagonal. The two triangles either lie
    # on opposite sides or have opposing signs. Test every possible diameter.
    cycle = tuple(points.index(p) for p in _hull(points))
    if len(cycle) != 4:
        raise ValueError("expected a nominal quadrilateral")
    bounds = [_bound(points, radii, cycle, pair, True) for pair in pairs]
    if min(bounds) <= 0:
        raise ValueError("lower separation failed")
    return dict(limit="lower", bound=min(bounds), checks=len(bounds),
                diameter_squared_upper=int(diameter_squared_upper))


def certificate(records):
    """Check the four original drawings. The separator is not an inclusion rule."""
    archived, _ = cases()
    rows = {}
    for key, count in (("I/K-17", 5), ("J/K-17", 6), ("I/V-17", 4), ("J/V-17", 4)):
        if key not in archived or records.get(key) != archived[key]:
            raise ValueError("expected the original printed reading " + key)
        rows[key] = _check(records[key], count)
    return dict(separator="3/8", records=rows)
