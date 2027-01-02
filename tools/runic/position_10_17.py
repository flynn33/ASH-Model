"""A common score pair for Kylver 10 (D) and 17 (E and F)."""
from fractions import Fraction as Q

from .position_witness import _supported
from .scale_geometry import cases
from .shape_measures import _vector, measure


LEFT, RIGHT, OTHER = "D/G88-A-10", "E/G88-A-17", "F/G88-A-17"
_FORK = ((40, Q(49, 2)), (Q(103, 4), Q(717, 4)), (Q(81, 4), Q(197, 4)), (Q(263, 4), Q(175, 4)))
_CENTER = (34, 113)
# The lower piece of the stem is 307/303 times the upper piece.
_STEM = ((27, Q(149, 4)), (34 + Q(7*307, 303), Q(759, 4)))
_BRACKET = (Q(162, 1000), Q(163, 1000))


def _fork(case):
    return _supported(case, dict(zip(((43, 22), (25, 181), (23, 49), (63, 43)), _FORK, strict=True)))


def _cross(case, h, a):
    x, y = _vector(*_STEM)
    v = (a*x + h*y, a*y - h*x)
    m = _CENTER
    return _supported(case, {(28, 40): _STEM[0], (40, 187): _STEM[1],
                             (8, 102): (m[0]-v[0]/2, m[1]-v[1]/2),
                             (61, 124): (m[0]+v[0]/2, m[1]+v[1]/2)})


def certificate(records):
    """Certify the symbolic root without rounding it to an endpoint.

    With w the stem, the other run v = a w - h Jw has length below |w|/2.
    Each stem tip is within 3|w|/4 of the crossing. Thus |w| is the diameter.
    The two runs are the diagonals of their convex hull. Its double area
    is h |w|² and D = 2h / (2h + (1+a)² + h²).
    """
    archived, _ = cases()
    for key in (LEFT, RIGHT, OTHER):
        if key not in archived or records.get(key) != archived[key]:
            raise ValueError("expected original reading " + key)
    target = measure(_fork(records[RIGHT]))
    if target != measure(_fork(records[OTHER])):
        raise ValueError("fork scores differ")
    d, h = target["direction"], target["hull"]
    lo, hi = _BRACKET
    t = Q(303, 610)
    if not (0 < lo < hi and d > 0 and h > 0 and hi**2 + h**2 < Q(1, 4)
            and Q(1, 4) < t < Q(3, 4)
            and tuple(x+t*y for x, y in zip(_STEM[0], _vector(*_STEM))) == _CENTER):
        raise ValueError("uncertified crossing or diameter")
    radicand = 2*h*(1-d)/d - h*h
    if not (1+lo)**2 < radicand < (1+hi)**2:
        raise ValueError("score root outside the bracket")

    # The endpoint disks and noncollapse constraints are convex. Both ends
    # pass and every site is affine in a, covering sqrt(radicand) - 1.
    low, high = [measure(_cross(records[LEFT], h, a)) for a in _BRACKET]
    if not (low["hull"] == high["hull"] == h and high["direction"] < d < low["direction"]):
        raise ValueError("endpoint scores failed to bracket the target")
    return dict(left=LEFT, right=RIGHT, other=OTHER, direction=d, hull=h, fork=_FORK, stem=_STEM,
                center=_CENTER, radicand=radicand, a_bracket=_BRACKET)
