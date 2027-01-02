"""Closed endpoint disks for the two corrected-geometry scores."""
from fractions import Fraction
from math import isqrt

from .scale_geometry import number


def sqrt_up(x, unit):
    """Round sqrt(x) outward to a multiple of unit / 2**20, without floats."""
    x, unit = number(x), number(unit)
    if x < 0 or unit <= 0:
        raise ValueError("expected nonnegative radicand and positive unit")
    step = unit / (1 << 20)
    q = x / (step * step)
    root = isqrt(q.numerator // q.denominator)
    return step * (root + (root * root < q))


def _point(p):
    x, y = p
    return number(x), number(y)


def vertices(case):
    """Index segment endpoints, identifying only explicit common junctions.

    An ambiguous contact is relaxed for the outer bounds. A point near the
    interior of a run never becomes a new endpoint or moves that run.
    """
    g = case["geometry"]
    runs, radii = g["segments"], case["radii"]
    ids = {s["id"] for s in runs}
    if not runs or len(ids) != len(runs) or ids != set(radii):
        raise ValueError("need unique segment IDs and endpoint radii for every segment")
    groups = {}
    for index, contact in enumerate(g.get("contacts", [])):
        members = set(contact["segments"])
        choices = set(contact["alternatives"])
        if (len(members) < 2 or not members <= ids or not choices
                or not choices <= {"junction", "crossing"}):
            raise ValueError("invalid contact")
        if choices == {"junction"}:
            for name in members:
                key = (name, _point(contact["point"]))
                if key in groups:
                    raise ValueError("duplicate junction assignment")
                groups[key] = index

    points, edges, assigned = [], [], {}
    for s in runs:
        name = s["id"]
        a, b = map(_point, s["ends"])
        if a == b:
            raise ValueError("zero-length corrected segment")
        edge = []
        for p, raw in zip((a, b), radii[name], strict=True):
            r = number(raw)
            if r < 0:
                raise ValueError("negative endpoint radius")
            group = groups.get((name, p))
            if group in assigned:
                i = assigned[group]
                points[i] = (p, min(points[i][1], r))
            else:
                i = len(points)
                points.append((p, r))
                if group is not None:
                    assigned[group] = i
            edge.append(i)
        edges.append(tuple(edge))
    return points, edges
