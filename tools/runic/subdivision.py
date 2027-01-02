"""Compare exact subdivision with a control that discards endpoint dependence."""
from fractions import Fraction
from itertools import pairwise

from .sensitivity import endpoints, segment


def _chain(ends, radii, parts):
    """Interpolate each point and its marginal radius from the original endpoints."""
    a, b = ends
    ra, rb = radii
    for i in range(parts + 1):
        t = Fraction(i, parts)
        yield tuple((1-t)*x + t*y for x, y in zip(a, b, strict=True)), (1-t)*ra + t*rb


def _decision(signs, count):
    if {"positive", "negative"} <= signs:
        return "yes"
    if count == 1 or None not in signs:
        return "no"
    return "unresolved"


def analyze(case, parts):
    """Check children locally, leaving gap and contact data on the original runs."""
    if type(parts) is not int or parts < 2:
        raise ValueError("expected at least two equal parts")
    source = endpoints(case)
    inherited, independent = set(), set()
    lost = 0
    for run in case["geometry"]["segments"]:
        key = run["id"]
        parent = source["segments"][key]
        radii = case["radii"][key]
        a, b = run["ends"]
        # Differences of the interpolation weights give the two contributions
        # to displacement error. These are not new endpoint measurements.
        contributions = [Fraction(r, parts) for r in radii]
        for (p, rp), (q, rq) in pairwise(_chain((a, b), radii, parts)):
            child = segment((p, q), contributions)
            if (any(parts*(v-u) != y-x for u, v, x, y in zip(p, q, a, b, strict=True))
                    or parts*child["radius_sum"] != parent["radius_sum"]
                    or any(child[k] != parent[k] for k in ("slant", "axis", "nonzero"))):
                raise ValueError(f"{key}: subdivision changed the inherited displacement test")
            inherited.add(child["slant"])
            # Negative control only. Drop the common parent and add marginal bounds.
            sign = segment((p, q), (rp, rq))["slant"]
            independent.add(sign)
            lost += parent["slant"] is not None and sign is None

    # Collapse each chain to one original run. Only the control counts children.
    n = len(source["segments"])
    return dict(inherited=_decision(inherited, n), independent=_decision(independent, parts*n),
                children=parts*n, lost_signs=lost)
