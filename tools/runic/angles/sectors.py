"""Exact cyclic sectors on corrected, incident straight segments."""
from fractions import Fraction as Q
from itertools import pairwise
from math import atan2, degrees, gcd

from ..junction_order import fraction, point


def vector(p, q):
    return q[0]-p[0], q[1]-p[1]


def angle(u, v):
    """Primitive dot/determinant pair. Positive multiples encode one oriented angle."""
    a, b = u
    x, y = v
    dot, det = a*x+b*y, a*y-b*x
    r, s = dot.numerator*det.denominator, det.numerator*dot.denominator
    divisor = gcd(r, s)
    if not divisor:
        raise ValueError("zero ray")
    return r//divisor, s//divisor


def display(key):
    return degrees(atan2(key[1], key[0])) % 360


def _bearing(v):
    x, y = v
    if not x and not y:
        raise ValueError("zero ray")
    # Cosine decreases on the upper half and increases on the lower half.
    lower = y < 0
    t = Q(x, abs(x)+abs(y))
    return lower, t if lower else -t


def sectors(rays):
    """Order starts at +x. Positive turns appear clockwise in the crop frame."""
    if len(rays) < 2:
        raise ValueError("contact needs at least two rays")
    order = tuple(sorted(rays, key=lambda k: _bearing(rays[k])))
    keys = tuple(angle(rays[i], rays[j]) for i, j in pairwise(order + order[:1]))
    if (1, 0) in keys:
        raise ValueError("overlapping rays")
    return order, keys


def cycle(keys):
    """Forget start and sense at a single isolated junction."""
    return min(seq[i:]+seq[:i] for seq in (keys, keys[::-1]) for i in range(len(seq)))


def contacts(geometry):
    lines = {s['id']: tuple(map(point, s['ends'])) for s in geometry['segments']}
    if len(lines) != len(geometry['segments']) or geometry['gaps']:
        raise ValueError("distinct complete segments required")
    rows = []
    for mark in geometry['contacts']:
        p = point(mark['point'])
        rays, through = {}, []
        for name in mark['segments']:
            a, b = lines[name]
            u = fraction(a, p, b)
            if not 0 <= u <= 1:
                raise ValueError("contact outside segment")
            if 0 < u < 1:
                through.append(name)
            for i, tip in enumerate((a, b)):
                if tip != p:
                    rays[f"{name}.{i}"] = vector(p, tip)
        order, keys = sectors(rays)
        rows.append(dict(point=p, alternatives=mark['alternatives'], through=through,
                         subdivision=keys == ((-1, 0), (-1, 0)), rays=order,
                         sectors=keys, degrees=[f"{display(k):.3f}" for k in keys]))
    return rows
