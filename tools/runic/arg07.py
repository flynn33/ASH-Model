"""Restricted shared projections of marked stars, with exhaustive edge assignment."""
from itertools import permutations
from math import perm

from .arg02 import ORIGIN, TIPS, controls, point
from .arg03 import digest


CALIBRATION = TIPS + ((2, 1), (-2, 1))


def cube_edges(d):
    """Generate undirected edges from the end with the changing bit zero."""
    if d not in (8, 9, 10):
        raise ValueError("unregistered dimension")
    for vertex in range(1 << d):
        for column in range(d):
            bit = 1 << (d-1-column)
            if not vertex & bit:
                yield vertex, vertex | bit, column


def fit(calibration, d, *, planar=False):
    """A single labelled training observation determines each column exactly."""
    if d not in (8, 9, 10) or planar and d != 9:
        raise ValueError("unregistered competitor")
    if len(calibration) != 10:
        raise ValueError("complete training grid required")
    columns = [point(t) for t in calibration[:d]]
    if ORIGIN in columns or len(set(columns)) != d:
        raise ValueError("degenerate projected edges")
    fit = dict(model="plane" if planar else f"Q{d}", matrix=list(zip(*columns)),
               parameters=2*d, training=digest(calibration), alignment_parameters=0)
    return dict(**fit, lock=digest(fit))


def project(fit, vertex):
    """Multiply a real 2-by-d matrix by the displayed binary vertex."""
    d = len(fit["matrix"][0])
    if type(vertex) is not int or not 0 <= vertex < 1 << d:
        raise ValueError("invalid vertex")
    return tuple(sum(c for i, c in enumerate(row) if vertex & (1 << (d-1-i)))
                 for row in fit["matrix"])


def reconstruct(fit, drawing, *, budget=720):
    """Star edges must emanate from the marked origin. Never tune on a target."""
    if fit["lock"] != digest({k: v for k, v in fit.items() if k != "lock"}):
        raise ValueError("altered training fit")
    planar = fit["model"] == "plane"
    dictionary = list(zip(*fit["matrix"], strict=True))
    d = len(dictionary)
    if not drawing or any(point(p) != ORIGIN or point(q) == ORIGIN for p, q in drawing):
        return dict(failure="not a marked star", unmatched=len(drawing), trials=0)
    tips = [point(q) for _, q in drawing]
    if len(set(tips)) != len(tips):
        return dict(failure="coincident tips", unmatched=len(tips), trials=0)
    if len(tips) > 3 or perm(d, len(tips)) > budget:
        return dict(failure="outside search budget", unmatched=len(tips), trials=0)
    columns = dictionary if planar else [project(fit, 1 << (d-1-i)) for i in range(d)]
    costs = [[(x-u)**2+(y-v)**2 for u, v in columns] for x, y in tips]
    best, ties, count = None, 0, 0
    for assignment in permutations(range(d), len(tips)):
        count += 1
        loss = sum(c[j] for c, j in zip(costs, assignment, strict=True))
        if best is None or loss < best:
            best, winner, ties = loss, assignment, 1
        elif loss == best:
            ties += 1
    return dict(failure=None, trials=count, ties=ties, columns=[j+1 for j in winner],
                cube_edges=None if planar else [(0, 1 << (d-1-i)) for i in winner],
                segments=[(ORIGIN, columns[i]) for i in winner], loss=best,
                tip_errors_squared=[c[j] for c, j in zip(costs, winner, strict=True)],
                junction_error=0, unmatched=0)


def targets():
    return {**controls(), "S25": [(ORIGIN, TIPS[0]), (ORIGIN, CALIBRATION[8])],
            "S26": [(ORIGIN, TIPS[0]), (ORIGIN, CALIBRATION[9])]}
