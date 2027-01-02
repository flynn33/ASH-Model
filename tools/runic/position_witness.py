"""Exact joint score collision for Kylver 06 (C, D) and 24 (E)."""
from fractions import Fraction as Q

from .scale_geometry import cases
from .score_paths import _allowed, _markers, _place, _sites
from .shape_measures import _det, _vector, measure


LEFT, SUBDIVIDED, RIGHT = "C/G88-A-06", "D/G88-A-06", "E/G88-A-24"
_TIPS = ((Q(49, 2), 24), (Q(65, 2), Q(131, 2)))
_CHAIN = ((Q(215, 4), Q(159, 4)), (30, Q(103, 4)), (8, Q(205, 4)),
          (10, Q(269, 4)), (Q(115, 4), 100), (Q(147, 2), Q(573, 4)))
_DIAGONAL = ((Q(121, 2), Q(295, 4)), (Q(45, 2), Q(695, 4)))
_BRACKET = (Q(306, 1000), Q(307, 1000))


def _supported(case, moves):
    g = case["geometry"]
    radii, _ = _sites(case)
    if (case["status"] != "recorded" or g["gaps"] or radii.keys() != moves.keys()
            or not _allowed(_markers(g, radii), radii, moves)):
        raise ValueError("unsupported position witness")
    return _place(g, moves)


def _bend(case, h, t, subdivided):
    p, q = _TIPS
    x, y = _vector(p, q)
    apex = p[0] + t*x - h*y, p[1] + t*y + h*x
    moves = {(26, 23): p, (31, 68): q}
    if subdivided:
        moves[5, 43] = apex
        moves[19, 26] = tuple((4*a+b)/5 for a, b in zip(p, apex))
        moves[19, 51] = tuple((a+b)/2 for a, b in zip(apex, q))
    else:
        moves[6, 42] = apex
    return _supported(case, moves)


def _six_runs(case):
    sites = ((52, 42), (29, 23), (12, 54), (12, 64), (33, 96), (73, 146), (60, 71), (23, 171))
    return _supported(case, dict(zip(sites, _CHAIN + _DIAGONAL, strict=True)))


def _intersection(geometry):
    """Check the interior intersection while leaving its graph alternatives open."""
    ends = {s["id"]: s["ends"] for s in geometry["segments"]}
    a, b = ends["s5"]
    c, d = ends["s6"]
    u, v, w = _vector(a, b), _vector(c, d), _vector(a, c)
    det = _det(u, v)
    if not det:
        raise ValueError("parallel diagonals")
    s, t = Q(_det(w, v), det), Q(_det(w, u), det)
    if not (0 < s < 1 and 0 < t < 1):
        raise ValueError("diagonals must intersect in their interiors")
    return dict(s5=s, s6=t, point=tuple(x+s*y for x, y in zip(a, u)))


def certificate(records):
    """Prove exact equality, leaving the irrational bend coordinate symbolic.

    For w = q-p and J(x,y) = (-y,x), put m = p + t w + h Jw. The two
    arms from m to p and q have determinant magnitude h |w|² and dot
    product (h² - t(1-t)) |w|². The tip pair realizes the diameter
    throughout the bracket. Hence H=h. With positive arm dot product,
    T is the squared length of the arm sum, so D=2h/(2h+(1-2t)²+4h²).
    D's interior subdivision points change neither score.
    """
    archived, _ = cases()
    for key in (LEFT, SUBDIVIDED, RIGHT):
        if key not in archived or records.get(key) != archived[key]:
            raise ValueError("expected original reading " + key)
    moved = _six_runs(records[RIGHT])
    target = measure(moved)
    d, h = target["direction"], target["hull"]
    lo, hi = _BRACKET
    if not (0 < lo < hi < Q(1, 2) and h*h > Q(1, 4)
            and h*h + max(hi*hi, (1-lo)**2) < 1 and d > 0):
        raise ValueError("uncertified arm signs or diameter")

    # t = (1 - sqrt(radicand))/2 is strictly between the two rational ends.
    radicand = 2*h*(1-d)/d - 4*h*h
    if not (1-2*hi)**2 < radicand < (1-2*lo)**2:
        raise ValueError("score root outside the bracket")

    # Every point moves affinely. Closed disks and the positive-projection
    # constraints are convex, so checking both ends covers the whole interval.
    for key in (LEFT, SUBDIVIDED):
        a, b = [measure(_bend(records[key], h, t, key == SUBDIVIDED)) for t in _BRACKET]
        if not (a["hull"] == b["hull"] == h and a["direction"] < d < b["direction"]):
            raise ValueError("endpoint scores failed to bracket the target")
    return dict(left=LEFT, subdivided=SUBDIVIDED, right=RIGHT, direction=d, hull=h, tips=_TIPS,
                chain=_CHAIN, diagonal=_DIAGONAL, radicand=radicand, t_bracket=_BRACKET,
                original_intersection=_intersection(records[RIGHT]["geometry"]),
                moved_intersection=_intersection(moved))
