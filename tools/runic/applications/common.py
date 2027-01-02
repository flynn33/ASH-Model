"""Exact, undamaged straight runs for the ARG-26 offline experiments."""
from itertools import combinations, pairwise

from ..angles.sectors import vector
from ..geometry.arg21 import Graph
from ..junction_order import point


def determinant(u, v):
    return u[0] * v[1] - u[1] * v[0]


def intersection(first, second):
    """Return a closed-segment contact or None. Inputs have rational coordinates."""
    a, b = first
    c, d = second
    u, v, w = vector(a, b), vector(c, d), vector(a, c)
    den = determinant(u, v)
    if not den:
        if determinant(w, u):
            return None
        lo = max(min(a, b), min(c, d))
        hi = min(max(a, b), max(c, d))
        if lo < hi:
            raise ValueError("overlapping runs")
        return lo if lo == hi else None
    s, t = determinant(w, v) / den, determinant(w, u) / den
    if 0 <= s <= 1 and 0 <= t <= 1:
        return a[0] + s * u[0], a[1] + s * u[1]
    return None


def graph(lines, through):
    """Insert exact contact vertices without moving, joining or trimming any line."""
    runs = [(point(a), point(b)) for a, b in lines]
    if any(a == b for a, b in runs):
        raise ValueError("zero length run")
    marks = [set(run) for run in runs]
    free = set()
    for i, j in combinations(range(len(runs)), 2):
        p = intersection(runs[i], runs[j])
        if p is not None:
            marks[i].add(p)
            marks[j].add(p)
            if through and p not in runs[i] and p not in runs[j]:
                free.add(p)
    return Graph(tuple(tuple(sorted(row)) for row in marks), frozenset(free))


def contact_bit(g):
    """Parity of adjacent pairs of continuing three-ray contacts along a run."""
    return sum(len(g.rays[a]) == len(g.rays[b]) == 3
               for run in g.runs for a, b in pairwise(run[1:-1])) % 2
