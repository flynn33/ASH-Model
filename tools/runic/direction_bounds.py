"""Rational enclosures of direction spread on the submitted endpoint disks."""
from dataclasses import dataclass, field
from fractions import Fraction
from itertools import combinations_with_replacement

from .endpoint_model import sqrt_up, vertices
from .shape_measures import _vector, measure


def _add(gradient, key, factor, vector):
    x, y = gradient.get(key, (0, 0))
    gradient[key] = x + factor*vector[0], y + factor*vector[1]


def _support(gradient, radii, unit):
    """Maximum linear error on a product of disks, rounded outward."""
    return sum(radii[k]*sqrt_up(x*x + y*y, unit) for k, (x, y) in gradient.items())


@dataclass
class _Plane:
    constant: Fraction = Fraction(0)
    gradient: dict = field(default_factory=dict)

    def add(self, constant, slope, gradient, weight):
        self.constant += weight*constant
        for k, vector in gradient.items():
            _add(self.gradient, k, weight*slope, vector)


def _envelopes(points, edges, radii, unit, cross):
    """Affine lower and upper bounds for the entire ordered-pair sum."""
    low, high = _Plane(), _Plane()
    vectors = [_vector(points[i][0], points[j][0]) for i, j in edges]
    errors = [radii[i] + radii[j] for i, j in edges]
    for i, j in combinations_with_replacement(range(len(edges)), 2):
        if cross and i == j:
            continue  # The determinant of a vector with itself vanishes exactly.
        weight = 1 if i == j else 2
        (x, y), (u, v) = vectors[i], vectors[j]
        if cross:
            a, left, right = x*v - y*u, (v, -u), (-y, x)
        else:
            a, left, right = x*u + y*v, (u, v), (x, y)
        gradient = {}
        for (start, end), derivative in ((edges[i], left), (edges[j], right)):
            _add(gradient, start, -1, derivative)
            _add(gradient, end, 1, derivative)

        # The signed product is a + g + q, with |g| <= L (linear part)
        # and |q| <= E (bilinear remainder). The self-dot has q >= 0.
        limit = _support(gradient, radii, unit)
        error = errors[i]*errors[j]
        loss = 0 if i == j else error
        if abs(a) > limit + loss:
            low.add(abs(a) - loss, 1 if a > 0 else -1, gradient, weight)
        # Otherwise zero is a lower bound. The chord on [-L,L] bounds
        # |a + g| above by M + (a/M)g, with M = max(|a|, L).
        m = max(abs(a), limit)
        high.add(m + error, a/m if m else 0, gradient, weight)
    return low, high


def _limit(s, t, radii, unit, upper):
    """Test (1-d)S - dT directly so a junction has only one displacement."""
    lo, hi = Fraction(0), Fraction(1, 2)
    # Each accepted bound is a certificate. Twenty halvings set only the
    # search resolution and never round an uncertified endpoint inward.
    for _ in range(20):
        d = (lo + hi)/2
        constant = (1-d)*s.constant - d*t.constant
        gradient = {}
        for plane, weight in ((s, 1-d), (t, -d)):
            for k, vector in plane.gradient.items():
                _add(gradient, k, weight, vector)
        error = _support(gradient, radii, unit)
        if upper:
            if constant + error <= 0:
                hi = d
            else:
                lo = d
        elif constant - error >= 0:
            lo = d
        else:
            hi = d
    return hi if upper else lo


def bounds(case):
    """Enclose D for every placement with nonzero runs, even if some could collapse.

    The universal upper bound is 1/2. Write u_i = (cos 2θ_i, sin 2θ_i)
    for each direction and x = u_i · u_j. The dot minus determinant in
    absolute values, divided by the product of lengths, is
    (sqrt(1+x) - sqrt(1-x))/sqrt(2). Its binomial series contains only
    positive coefficients of odd powers. Each double sum of x^k weighted
    by the two lengths is the squared norm of sum_i length_i u_i^{⊗k}.
    Hence T >= S (apply the series to t*x for 0<t<1 and let t tend to 1).
    """
    points, edges = vertices(case)
    if len(edges) == 1:
        return Fraction(0), Fraction(0)
    radii = [r for _, r in points]
    unit = max(radii)
    if not unit:
        d = measure(case["geometry"])["direction"]
        return d, d
    s_low, s_high = _envelopes(points, edges, radii, unit, cross=True)
    t_low, t_high = _envelopes(points, edges, radii, unit, cross=False)
    return (_limit(s_low, t_high, radii, unit, upper=False),
            _limit(s_high, t_low, radii, unit, upper=True))
