"""Exact control families for angle order at and between intersections."""
from fractions import Fraction as Q
from itertools import combinations, pairwise, permutations, product

from ..arg15 import controls
from ..junction_order import compare
from ..shape_measures import measure
from .sectors import angle, cycle, sectors

OUTER = ((10, 0), (-10, 0), (0, 10), (0, -10))
INNER = tuple((i*x, j*y) for x, y in [(3, 4), (4, 3)] for i, j in product((1, -1), repeat=2))
BRANCHES = ((1, 0), (Q(3, 5), Q(4, 5)), (Q(3, 5), Q(-4, 5)),
            (Q(4, 5), Q(3, 5)), (Q(4, 5), Q(-3, 5)))


def _baseline(edges, ratio2):
    m = measure(dict(segments=[dict(ends=e) for e in edges]))
    return m["direction"], m["hull"], ratio2


def _stars(count):
    for subset in combinations(INNER, count):
        rays = OUTER + subset
        _, gaps = sectors(dict(enumerate(rays)))
        pairs = [angle(a, b) for a, b in combinations(rays, 2)]
        # Map the outer square onto itself, testing actual short-tip coordinates.
        reference = min(tuple(sorted((i*p[swap], j*p[1-swap]) for p in subset))
                        for swap, i, j in product((0, 1), (1, -1), (1, -1)))
        edges = [((0, 0), v) for v in rays]
        yield dict(baseline=_baseline(edges, Q((40+5*count)**2, 400)),
                   all_pairs=sorted((d, abs(s)) for d, s in pairs),
                   unordered=sorted(gaps), cyclic=cycle(gaps), similar=reference)


def _branches():
    corners = ((0, 0), (4, 0), (4, 12), (0, 12))
    frame = list(zip(corners, corners[1:] + corners[:1]))
    for word in permutations(BRANCHES):
        edges = [((0, y), (a, y+b)) for y, (a, b) in zip(range(2, 11, 2), word, strict=True)]
        tips = tuple(sorted(end for _, end in edges))
        reflected = tuple(sorted((x, 12-y) for x, y in tips))
        # Only these two corner maps preserve the unique side with branches.
        local = tuple(cycle(sectors({1: (0, 1), 2: (0, -1), 3: v})[1]) for v in word)
        directed = tuple(angle((0, 1), v) for v in word)
        reversed_side = tuple(angle((0, -1), v) for v in word[::-1])
        # Use the unsigned angle to the increasing end, keeping that end common.
        oriented = min(tuple((d, abs(s)) for d, s in seq) for seq in (directed, reversed_side))
        yield dict(baseline=_baseline(frame+edges, Q(37**2, 160)), pooled=sorted(local),
                   unsigned=min(local, local[::-1]), directed=oriented, similar=min(tips, reflected))


def _count(groups):
    total = matches = 0
    ties = {}
    for group in groups:
        for a, b in combinations(list(group), 2):
            total += 1
            same = a['similar'] == b['similar']
            matches += same
            for key in a.keys() - {'similar'}:
                tied = a['baseline'] == b['baseline'] and a[key] == b[key]
                if same and not tied:
                    raise ValueError(f"similarity incorrectly separated by {key}")
                ties[key] = ties.get(key, 0) + tied
    return dict(pairs=total, similar=matches, false_separations=0,
                ties={k: dict(total=v, false=v-matches) for k, v in sorted(ties.items())})


def audit():
    steps = list(controls()["steps"].values())
    failures = 0
    for a, b in combinations(steps, 2):
        flags = compare(a, b)
        if not all(flags[:4]):
            raise ValueError("unexpected step baseline")
        for path in (a, b):
            directions = [tuple(y-x for x, y in zip(*run.points)) for run in path.runs]
            if [angle(u, v) for u, v in pairwise(directions)] != [(0, 1), (0, -1)]:
                raise ValueError("unexpected step turn")
        failures += not flags[-1]
    return dict(one=_count(_stars(n) for n in range(9)), several=_count([_branches()]),
                steps=dict(pairs=3, false_ties=failures))
