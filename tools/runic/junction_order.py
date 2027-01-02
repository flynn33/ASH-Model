"""Exact comparisons of documented runs on small, complete straight-line drawings."""
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction as Q
from functools import cached_property
from itertools import combinations, pairwise

from .length import same_sum, terms
from .scale_geometry import number
from .shape_measures import measure


def point(p):
    x, y = p
    return number(x), number(y)


def distance2(a, b):
    return sum((x-y)**2 for x, y in zip(a, b, strict=True))


def fraction(a, p, b):
    """Parameter of p on AB. A point near the supporting line is insufficient."""
    x, y = b[0]-a[0], b[1]-a[1]
    u, v = p[0]-a[0], p[1]-a[1]
    if a == b or x*v != y*u:
        raise ValueError("nondegenerate collinear run required")
    return Q(x*u+y*v, x*x+y*y)


@dataclass(frozen=True)
class Run:
    """Two ends, with any internal junctions in traversal order."""
    points: tuple
    sources: tuple

    def __post_init__(self):
        pts = tuple(map(point, self.points))
        if len(pts) < 2 or pts[0] == pts[-1] or not self.sources:
            raise ValueError("nonempty run and provenance required")
        object.__setattr__(self, "points", pts)
        if not all(a < b for a, b in pairwise((0, *self.positions, 1))):
            raise ValueError("contact outside segment or out of order")

    @cached_property
    def positions(self):
        return tuple(fraction(self.points[0], p, self.points[-1]) for p in self.points[1:-1])

    def signature(self, mapping, folded):
        # The same correspondence carries branch attachments through both orientations.
        pts = tuple(mapping[p] for p in self.points)
        values = self.positions
        if pts[0] > pts[-1]:
            pts = pts[::-1]
            values = tuple(1-x for x in reversed(values))
        if folded:
            values = tuple(min(u, 1-u) for u in values)
        return pts, values


@dataclass(frozen=True)
class Drawing:
    """Shared point keys mean reviewed joins. Crossings in interiors need no key."""
    runs: tuple

    def __post_init__(self):
        if not self.runs:
            raise ValueError("empty drawing")
        for r in self.runs:
            if any(self.degree[p] < 3 for p in r.points[1:-1]):
                raise ValueError("unsupported interior junction")

    @cached_property
    def degree(self):
        return Counter(p for r in self.runs for e in pairwise(r.points) for p in e)

    @cached_property
    def edges(self):
        edges = Counter()
        for r in self.runs:
            for u, v in pairwise(r.points):
                edges[u, v] += 1
                edges[v, u] += 1
        return edges

    @cached_property
    def scores(self):
        g = dict(segments=[dict(ends=[r.points[0], r.points[-1]]) for r in self.runs])
        m = measure(g)
        return m["direction"], m["hull"], terms(g)

    @cached_property
    def distances(self):
        raw = {(u, v): distance2(u, v) for u in self.degree for v in self.degree}
        diameter2 = max(raw.values())
        return {key: d/diameter2 for key, d in raw.items()}

    def correspondences(self, other, metric=False):
        """Extend one incidence-preserving bijection at a time, pruning on assigned pairs."""
        if sorted(self.degree.values()) != sorted(other.degree.values()):
            return
        order = sorted(self.degree, key=lambda p: -self.degree[p])
        mapping = {}

        def visit(i):
            if i == len(order):
                yield mapping.copy()
                return
            p = order[i]
            for q, degree in other.degree.items():
                if degree != self.degree[p] or q in mapping.values():
                    continue
                if any(self.edges[p, u] != other.edges[q, v] or
                       (metric and self.distances[p, u] != other.distances[q, v])
                       for u, v in mapping.items()):
                    continue
                mapping[p] = q
                yield from visit(i+1)
                del mapping[p]

        yield from visit(0)

    def signature(self, mapping, folded):
        return Counter(r.signature(mapping, folded) for r in self.runs)

    @cached_property
    def reference(self):
        identity = {p: p for p in self.degree}
        return tuple(self.signature(identity, folded) for folded in (True, False))


def compare(left, right):
    """Return four nested equalities and an independent full-distance decision."""
    similar = next(left.correspondences(right, metric=True), None) is not None
    a, b = left.scores, right.scores
    triple = a[:2] == b[:2] and same_sum(a[2], b[2])
    graph = folded = ordered = False
    if triple:
        for mapping in left.correspondences(right):
            graph = True
            if left.signature(mapping, True) == right.reference[0]:
                folded = True
                if left.signature(mapping, False) == right.reference[1]:
                    ordered = True
                    break
    return triple, graph, folded, ordered, similar


def reduce_runs(pieces, through_branches=False):
    """Suppress exact straight subdivisions. Only grid fixtures declare through sides at branches."""
    runs = list(pieces)
    while True:
        degree = Counter(p for r in runs for edge in pairwise(r.points) for p in edge)
        for i, j in combinations(range(len(runs)), 2):
            x, y = runs[i], runs[j]
            ends = {x.points[0], x.points[-1]} & {y.points[0], y.points[-1]}
            if len(ends) != 1:
                continue
            p, = ends
            if degree[p] != 2 and not through_branches:
                continue
            a = x.points if p == x.points[-1] else x.points[::-1]
            b = y.points if p == y.points[0] else y.points[::-1]
            try:
                t = fraction(a[0], p, b[-1])
            except ValueError:
                continue
            if 0 < t < 1:
                mid = (p,) if degree[p] > 2 else ()
                runs[i] = Run(a[:-1]+mid+b[1:], x.sources+y.sources)
                runs.pop(j)
                break
        else:
            return Drawing(tuple(runs))
