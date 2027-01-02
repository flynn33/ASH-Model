"""Exact orientation-independent summaries of the submitted straight segments."""
from itertools import combinations, product

from .scale_geometry import number


def _vector(a, b):
    return b[0] - a[0], b[1] - a[1]


def _det(a, b):
    return a[0]*b[1] - a[1]*b[0]


def _hull(points):
    """Counterclockwise convex hull, dropping duplicate and intermediate points."""
    ordered = sorted(set(points))
    if len(ordered) < 3:
        return ordered

    def chain(sequence):
        result = []
        for p in sequence:
            while len(result) >= 2:
                a, b = result[-2:]
                if _det(_vector(a, b), _vector(a, p)) > 0:
                    break
                result.pop()
            result.append(p)
        return result[:-1]

    return chain(ordered) + chain(reversed(ordered))


def _edges(polygon):
    return zip(polygon, polygon[1:] + polygon[:1])


def measure(geometry):
    """Measure supplied coordinates only. Contact labels and uncertainty are separate."""
    points, vectors = [], []
    for run in geometry["segments"]:
        (x, y), (u, v) = run["ends"]
        a, b = (number(x), number(y)), (number(u), number(v))
        if a == b:
            raise ValueError("zero-length corrected segment")
        points.extend((a, b))
        vectors.append(_vector(a, b))
    if not vectors:
        raise ValueError("need at least one corrected segment")

    # Ordered pairs include self-pairs so a split retains its full dot-product weight.
    cross = dot = 0
    for a, b in product(vectors, repeat=2):
        cross += abs(_det(a, b))
        dot += abs(a[0]*b[0] + a[1]*b[1])

    boundary = _hull(points)
    twice_area = abs(sum(_det(a, b) for a, b in _edges(boundary)))
    diameter_squared = max((x-u)**2 + (y-v)**2 for (x, y), (u, v) in combinations(boundary, 2))

    # A frame projects doubled directions onto a common axis. Both strict signs
    # occur in every frame iff the origin is strictly inside their convex hull.
    doubled = _hull((x*x - y*y, 2*x*y) for x, y in vectors)
    interior = len(doubled) >= 3 and all(_det(a, b) > 0 for a, b in _edges(doubled))
    return dict(direction=cross / (cross + dot), hull=twice_area / diameter_squared,
                nominal_all_frames=interior)
