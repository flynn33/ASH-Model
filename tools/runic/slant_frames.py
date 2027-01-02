"""Exact ARG-01 both-slant decisions over a continuously rotating frame."""
from fractions import Fraction
from math import lcm


def _integer_run(x, y, radius):
    # Positive rescaling of one displacement and its radius preserves its sign tests.
    if any(type(v) not in (int, Fraction) for v in (x, y, radius)):
        raise ValueError("expected integer or rational displacement and radius")
    if (x == y == 0) or radius < 0:
        raise ValueError("need a nonzero displacement and a nonnegative radius")
    scale = lcm(x.denominator, y.denominator, radius.denominator)
    return int(x*scale), int(y*scale), int(radius*scale)


def _sign(a, b, q):
    """Sign of a + b sqrt(q) for q > 0. Square only opposing terms."""
    if a*b < 0:
        a = a * (a*a - b*b*q)
    elif a == 0:
        a = b
    return (a > 0) - (a < 0)


def _frames(runs):
    # e = (a+b sqrt(q), c+d sqrt(q)) / m. Modulo a quarter turn, the two
    # endpoints of the positive slant arc cover all strict sign boundaries.
    for x, y, r in runs:
        m = x*x + y*y
        if m > 2*r*r:
            q = m - r*r
            yield r*y, x, -r*x, y, q, m
            yield r*x, y, r*y, -x, q, m


def _slant(run, frame, after):
    x, y, r = run
    if x*x + y*y <= 2*r*r:
        return 0
    a, b, c, d, q, m = frame
    # X=e·v and Y=det(e,v). At a boundary use the right derivative of the
    # tied coordinate for the next open interval. X'=Y and Y'=-X.
    xa, xb = a*x+c*y, b*x+d*y
    ya, yb = a*y-c*x, b*y-d*x

    def side(u, v, du, dv):
        above = _sign(u - m*r, v, q)
        below = _sign(u + m*r, v, q)
        if after and (above == 0 or below == 0):
            derivative = _sign(du, dv, q)
            above, below = above or derivative, below or derivative
        return 1 if above > 0 else -1 if below < 0 else 0

    return side(xa, xb, ya, yb) * side(ya, yb, -xa, -xb)


def outcomes(runs):
    """Return every possible fixed-frame verdict for (dx, dy, radius sum) triples."""
    runs = [_integer_run(*run) for run in runs]
    if not runs:
        raise ValueError("need at least one segment")
    if len(runs) == 1:
        return ["no"]
    results = set()
    for frame in _frames(runs):
        for after in (False, True):
            signs = {_slant(run, frame, after) for run in runs}
            if {-1, 1} <= signs:
                results.add("yes")
            else:
                results.add("unresolved" if 0 in signs else "no")
    # If no run ever clears both axes there were no events to visit.
    return sorted(results) or ["unresolved"]
