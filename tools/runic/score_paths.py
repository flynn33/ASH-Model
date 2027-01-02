"""Exhibit attainable score intervals by continuous motions of supported sites."""
from collections import defaultdict
from copy import deepcopy
from fractions import Fraction

from .endpoint_model import vertices
from .shape_measures import measure

SCORES = ("direction", "hull")


def _sites(case):
    # Use one movement even at an ambiguous crossing. This is a subset of
    # the placements covered by the outer bounds, with all incidences intact.
    points, edges = vertices(case)
    radii, neighbors = {}, defaultdict(set)
    for p, r in points:
        radii[p] = min(radii.get(p, r), r)
    for i, j in edges:
        a, b = points[i][0], points[j][0]
        neighbors[a].add(b)
        neighbors[b].add(a)
    return radii, neighbors


def _candidates(radii, neighbors):
    yield {}
    for p, r in radii.items():
        if not r:
            continue
        for x, y in ((5, 0), (0, 5), (3, 4), (3, -4), (4, 3), (4, -3)):
            for s in (-1, 1):
                yield {p: (p[0] + s*x*r/5, p[1] + s*y*r/5)}
        if len(neighbors[p]) == 2:
            a, b = sorted(neighbors[p])
            x, y = b[0]-a[0], b[1]-a[1]
            t = ((p[0]-a[0])*x + (p[1]-a[1])*y)/(x*x + y*y)
            if 0 < t < 1:
                yield {p: (a[0] + t*x, a[1] + t*y)}

    for axis in (0, 1):
        values = [p[axis] for p in radii]
        center = (min(values) + max(values))/2
        for s in (-1, 1):
            moved = {}
            for p, r in radii.items():
                sign = (p[axis] > center) - (p[axis] < center)
                q = list(p)
                q[axis] += sign*s*r
                moved[p] = tuple(q)
            yield moved


def _allowed(sites, radii, moves):
    if any((x-p[0])**2 + (y-p[1])**2 > radii[p]**2 for p, (x, y) in moves.items()):
        return False
    # A positive projection on the original separation at both ends of the
    # path keeps every pair of distinct sites apart throughout interpolation.
    for p in moves:
        for q in sites:
            if p != q:
                a, b = moves[p], moves.get(q, q)
                if (a[0]-b[0])*(p[0]-q[0]) + (a[1]-b[1])*(p[1]-q[1]) <= 0:
                    return False
    return True


def _place(g, moves):
    def shift(p):
        return None if p is None else list(moves.get(tuple(p), p))

    result = deepcopy(g)
    for s in result["segments"] + result["gaps"]:
        s["ends"] = [shift(p) for p in s["ends"]]
    for c in result["contacts"]:
        c["point"] = shift(c["point"])
    return result


def _markers(g, radii):
    sites = set(radii)
    sites.update(tuple(c["point"]) for c in g["contacts"])
    sites.update(tuple(p) for gap in g["gaps"] for p in gap["ends"] if p is not None)
    return sites


def placements(case):
    """Number proposals before checking them, with zero the saved reading."""
    radii, neighbors = _sites(case)
    g = case["geometry"]
    sites = _markers(g, radii)
    for index, moves in enumerate(_candidates(radii, neighbors)):
        if _allowed(sites, radii, moves):
            yield index, _place(g, moves)


def attained(case):
    """One path to each extremal witness suffices by continuity through index 0."""
    scores = {}
    for index, geometry in placements(case):
        row = measure(geometry)
        scores[index] = tuple(row[k] for k in SCORES)
    return scores


def fit_segments(case, target):
    """Try the other reading's submitted endpoints in the *same* frame.

    A bijection of sites must preserve the entire undirected segment multiset,
    regardless of segment IDs, order or direction. Keep original annotations.
    """
    def lines(geometry):
        return sorted(tuple(sorted(map(tuple, s["ends"]))) for s in geometry["segments"])

    g = case["geometry"]
    radii, _ = _sites(case)
    destinations, _ = _sites(target)
    if len(radii) != len(destinations):
        return None
    moves = {}
    for p in radii:
        distances = sorted(((x-p[0])**2 + (y-p[1])**2, (x, y)) for x, y in destinations)
        if distances[0][0] == distances[1][0]:
            return None
        moves[p] = distances[0][1]
    if len(set(moves.values())) != len(radii) or not _allowed(_markers(g, radii), radii, moves):
        return None
    moved = _place(g, moves)
    if lines(moved) == lines(target["geometry"]):
        return moved
    return None


def bend_06(key, case):
    """Extra construction for Kylver 06 with two subdivision sites in D."""
    top, corner, base = (25, 22), (5, 41), (32, 66)
    if key == "C/G88-A-06":
        moves = {(26, 23): top, (6, 42): corner, (31, 68): base}
    elif key == "D/G88-A-06":
        moves = {(26, 23): top, (5, 43): corner, (31, 68): base,
                 (19, 26): (20, Fraction(107, 4)), (19, 51): (Fraction(37, 2), Fraction(107, 2))}
    else:
        raise ValueError("expected a Kylver 06 reading")
    g = case["geometry"]
    radii, _ = _sites(case)
    if g["gaps"] or radii.keys() != moves.keys() or not _allowed(_markers(g, radii), radii, moves):
        raise ValueError("Kylver 06 construction unsupported")
    return _place(g, moves)
