"""Exact endpoint-score collision for Kylver 07 (D) and 09 (C)."""
from fractions import Fraction as Q
from itertools import combinations

from .position_witness import _supported
from .scale_geometry import cases
from .shape_measures import _det, _vector, measure


LEFT, RIGHT = "D/G88-A-07", "C/G88-A-09"


def _three_runs(case):
    # Tenths of the original coordinate unit. Endpoints are in submitted order.
    original = ((4, 31), (19, 184), (43, 39), (63, 184), (10, 94), (54, 121))
    moved = ((63, 328), (162, 1844), (402, 385), (645, 1815), (64, 952), (577, 1197))
    return _supported(case, {p: (Q(x, 10), Q(y, 10))
                             for p, (x, y) in zip(original, moved, strict=True)})


def _four_runs(case, d, h):
    """Solve for an upper tip from the hull ratio and the center from direction."""
    p, q = (Q(144, 10), Q(245, 10)), (Q(646, 10), Q(2005, 10))
    v, top = (Q(149, 10), Q(1961, 10)), Q(339, 10)
    # For the four tips in cyclic order p,u,q,v, the double area is
    # det(u-v,q-p). Use p,q as the diameter. Check the actual scores below.
    x, y = _vector(p, q)
    u = (v[0] + (h*(x*x + y*y) + x*(top-v[1]))/y, top)

    def cross(cx):
        arms = [_vector((cx, Q(1163, 10)), tip) for tip in (p, q, u, v)]
        return 2*sum(abs(_det(a, b)) for a, b in combinations(arms, 2))

    # In this sign region T is |p+u-q-v|². Each determinant is affine
    # in the center. Interpolate S for the desired S/T, then verify both
    # ratios exactly, independently of these sign and hull assumptions.
    dot = sum((a+b-c-e)**2 for a, b, c, e in zip(p, u, q, v))
    low, high = Q(406, 10), Q(407, 10)
    a, b = cross(low), cross(high)
    target = d*dot/(1-d)
    if not a < target < b:
        raise ValueError("direction target outside interpolation interval")
    cx = low + (high-low)*(target-a)/(b-a)
    return _supported(case, {(12, 26): p, (36, 115): (cx, Q(1163, 10)), (67, 199): q,
                             (70, 34): u, (12, 196): v})


def _s3_parameters(g):
    """Locate supporting-line intersections along s3, without snapping contacts."""
    ends = {s["id"]: s["ends"] for s in g["segments"]}
    a, b = ends["s3"]
    u = _vector(a, b)
    result = {}
    for name in ("s1", "s2"):
        c, d = ends[name]
        v = _vector(c, d)
        den = _det(u, v)
        if not den:
            raise ValueError("parallel lines in Kylver 09")
        if not 0 < Q(_det(_vector(a, c), u), den) < 1:
            raise ValueError("intersection outside the stave")
        result[name] = Q(_det(_vector(a, c), v), den)
    return result


def certificate(records):
    """Exhibit equal D,H under the endpoint model, without a graph inference."""
    archived, _ = cases()
    for key in (LEFT, RIGHT):
        if key not in archived or records.get(key) != archived[key]:
            raise ValueError("expected original reading " + key)
    right = _three_runs(records[RIGHT])
    target = measure(right)
    d, h = target["direction"], target["hull"]
    left = _four_runs(records[LEFT], d, h)
    actual = measure(left)
    if (actual["direction"], actual["hull"]) != (d, h):
        raise ValueError("position scores differ")
    return dict(left=LEFT, right=RIGHT, direction=d, hull=h,
                left_lines=[s["ends"] for s in left["segments"]],
                right_lines=[s["ends"] for s in right["segments"]],
                original_s3_parameters=_s3_parameters(records[RIGHT]["geometry"]),
                moved_s3_parameters=_s3_parameters(right))
