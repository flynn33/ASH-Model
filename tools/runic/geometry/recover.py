"""Reconstruct relative directions, then test the remaining shape freedom exactly."""
from collections import defaultdict, deque
from fractions import Fraction as Q
from itertools import combinations, pairwise
from math import isqrt

from ..angles.sectors import angle, sectors, vector


def pieces(packet):
    return [e for run in packet["runs"] for e in pairwise(run)]


def mask(graph):
    """Number by traversal, never by coordinates. Anchor each cyclic list by piece."""
    labels = {}
    runs = [[labels.setdefault(p, len(labels)) for p in run] for run in graph.runs]
    if not runs or any(len(r) < 2 for r in runs):
        raise ValueError("empty run")
    key = tuple(labels)
    data = dict(runs=runs, free=sorted(labels[p] for p in graph.free), angles=[])
    rays = defaultdict(dict)
    for i, (a, b) in enumerate(pieces(data)):
        if a == b:
            raise ValueError("collapsed piece")
        rays[a][i] = vector(key[a], key[b])
        rays[b][i] = vector(key[b], key[a])
    for v, incident in sorted(rays.items()):
        if len(incident) > 1:
            order, keys = sectors(incident)
            start = order.index(min(order))
            around = [[i, *k] for i, k in zip(order, keys, strict=True)]
            data["angles"].append([v, around[start:]+around[:start]])
    return data, key


def propagate(packet):
    """Use both senses of every directed constraint, including back edges."""
    edges = pieces(packet)
    neighbors = defaultdict(list)
    for vertex, ring in packet["angles"]:
        for (i, x, y), (j, *_) in pairwise(ring+ring[:1]):
            if not (x or y) or (x > 0 and y == 0):
                raise ValueError("degenerate sector")
            # Convert outgoing rays to directed piece vectors.
            if (edges[i][0] == vertex) != (edges[j][0] == vertex):
                x, y = -x, -y
            neighbors[i].append((j, x, y))
            neighbors[j].append((i, x, -y))
    direction, path, roots = {}, {}, []
    for root in range(len(edges)):
        if root in direction:
            continue
        roots.append(root)
        direction[root], path[root] = (1, 0), [root]
        queue = deque([root])
        while queue:
            i = queue.popleft()
            a, b = direction[i]
            for j, x, y in neighbors[i]:
                d = angle((1, 0), (a*x-b*y, a*y+b*x))
                if j in direction:
                    if direction[j] != d:
                        raise ValueError(f"conflicting paths {path[j]} and {path[i]+[j]} "
                                         f"give {direction[j]} and {d}")
                else:
                    direction[j], path[j] = d, path[i]+[j]
                    queue.append(j)
    return [direction[i] for i in range(len(edges))], roots


def closure(edges, directions):
    """Build a spanning tree. Each non-tree edge supplies x and y constraints."""
    neighbors = defaultdict(list)
    for i, (a, b) in enumerate(edges):
        neighbors[a].append((b, i, 1))
        neighbors[b].append((a, i, -1))
    paths = {edges[0][0]: {}}
    queue, seen = deque(paths), set()
    rows = [[1]+[0]*(len(edges)-1)+[1]]  # t0 = 1
    while queue:
        a = queue.popleft()
        for b, i, sign in neighbors[a]:
            if i in seen:
                continue
            seen.add(i)
            trail = {**paths[a], i: sign}
            if b not in paths:
                paths[b] = trail
                queue.append(b)
            else:
                for axis in (0, 1):
                    rows.append([(trail.get(k, 0)-paths[b].get(k, 0))*d[axis]
                                 for k, d in enumerate(directions)]+[0])
    if len(seen) != len(edges):
        raise ValueError("disconnected orientation components")
    return rows, [paths[v] for v in range(len(paths))]


def solve(rows):
    """One particular solution and a rational basis of homogeneous changes."""
    matrix = [list(map(Q, row)) for row in rows]
    n = len(matrix[0])-1
    pivots, free = [], []
    for i in range(n):
        r = len(pivots)
        ix = next((j for j in range(r, len(matrix)) if matrix[j][i]), None)
        if ix is None:
            free.append(i)
            continue
        matrix[r], matrix[ix] = matrix[ix], matrix[r]
        matrix[r] = [x/matrix[r][i] for x in matrix[r]]
        for j, row in enumerate(matrix):
            if j != r and row[i]:
                matrix[j] = [x-row[i]*y for x, y in zip(row, matrix[r], strict=True)]
        pivots.append(i)
    if any(row[-1] for row in matrix[len(pivots):]):
        raise ValueError("inconsistent closure or ratio")
    value = [Q(0)]*n
    for j, i in enumerate(pivots):
        value[i] = matrix[j][-1]
    basis = []
    for k in free:
        v = [Q(0)]*n
        v[k] = Q(1)
        for j, i in enumerate(pivots):
            v[i] = -matrix[j][k]
        basis.append(v)
    return value, basis


def dot(u, v):
    return u[0]*v[0]+u[1]*v[1]


def det(u, v):
    return u[0]*v[1]-u[1]*v[0]


def norm2(u):
    return dot(u, u)


def metric(points):
    distances = [norm2(vector(p, q)) for p, q in combinations(points, 2)]
    diameter = max(distances)
    return tuple(Q(x, diameter) for x in distances)


def meets(a, b, c, d):
    """Closed segments, including a collinear overlap or a new tip contact."""
    for i in (0, 1):
        if max(min(a[i], b[i]), min(c[i], d[i])) > min(max(a[i], b[i]), max(c[i], d[i])):
            return False
    for p, q, r, s in ((a, b, c, d), (c, d, a, b)):
        if det(vector(p, q), vector(p, r))*det(vector(p, q), vector(p, s)) > 0:
            return False
    return True


def verify(packet, points, ds, ratios):
    """Check each placement directly, independently of propagation and elimination."""
    edges = pieces(packet)
    if len(set(points)) != len(points):
        raise ValueError("coincident vertices")
    vectors = [vector(points[a], points[b]) for a, b in edges]
    for u, v in zip(vectors, ds, strict=True):
        if det(u, v) or dot(u, v) <= 0:
            raise ValueError("nonpositive or inconsistent direction")
    for i, j, square in ratios:
        if norm2(vectors[i]) != square*norm2(vectors[j]):
            raise ValueError("incorrect ratio")
    for (a, b), (c, d) in combinations(edges, 2):
        if {a, b}.isdisjoint((c, d)) and meets(points[a], points[b], points[c], points[d]):
            raise ValueError("undeclared contact")
    rays, through = defaultdict(dict), defaultdict(int)
    for i, (a, b) in enumerate(edges):
        rays[a][i] = vectors[i]
        rays[b][i] = vector(points[b], points[a])
    for run in packet["runs"]:
        for i, b in enumerate(run[1:-1], 1):
            u = vector(points[run[i-1]], points[b])
            v = vector(points[b], points[run[i+1]])
            if det(u, v) or dot(u, v) <= 0:
                raise ValueError("broken run or contact order")
            through[b] += 1
    for b in packet["free"]:
        if through[b] < 2 or 2*through[b] != len(rays[b]):
            raise ValueError("unsupported crossing")
    rings = dict(packet["angles"])
    if len(rings) != len(packet["angles"]) or rings.keys() != {v for v in rays if len(rays[v]) > 1}:
        raise ValueError("missing or extra angular constraint")
    for b, ring in rings.items():
        if sorted(i for i, _, _ in ring) != sorted(rays[b]):
            raise ValueError("incorrect incident rays")
        # Check that the sequence winds once relative to its first ray.
        ref = rays[b][ring[0][0]]
        last = None
        for (i, x, y), (j, *_) in pairwise(ring+ring[:1]):
            u, v = rays[b][i], rays[b][j]
            q = dot(u, v), det(u, v)
            if det(q, (x, y)) or dot(q, (x, y)) <= 0 or (not y and x >= 0):
                raise ValueError("sector mismatch")
            side = det(ref, u)
            half = side < 0 or (not side and dot(ref, u) < 0)
            if last and (half < last[0] or (half == last[0] and det(last[1], u) <= 0)):
                raise ValueError("cyclic order mismatch")
            last = half, u


def coordinate_freedom(edges, ds, coefficients):
    """Independent rank calculation on vertex positions using fraction-free row insertion."""
    n = 2*(1+max(max(e) for e in edges))
    rows = {}

    def insert(row):
        for k in range(n):
            if row[k]:
                if k not in rows:
                    rows[k] = row
                    return
                ref = rows[k]
                row = [ref[k]*x-row[k]*y for x, y in zip(row, ref, strict=True)]

    for p in edges[0]:
        for axis in (0, 1):  # both ends fixed
            row = [0]*n
            row[2*p+axis] = 1
            insert(row)
    for (a, b), (x, y) in zip(edges, ds, strict=True):
        row = [0]*n
        row[2*a:2*a+2], row[2*b:2*b+2] = [-y, x], [y, -x]
        insert(row)
    # If t_i/t_j = a/b, use b * delta_i / d_i = a * delta_j / d_j
    # on the first nonzero axis of each bearing, clearing denominators.
    axis = [int(dx == 0) for dx, _ in ds]
    for i, j, tij in coefficients:
        row = [0]*n
        for k, m in ((i, tij.denominator*ds[j][axis[j]]), (j, -tij.numerator*ds[i][axis[i]])):
            a, b = edges[k]
            row[2*a+axis[k]] -= m
            row[2*b+axis[k]] += m
        insert(row)
    return n-len(rows)


def ratio_order(edges):
    pairs = combinations(range(len(edges)), 2)
    return sorted(pairs, key=lambda ij: set(edges[ij[0]]).isdisjoint(edges[ij[1]]))


def positive_root(q):
    n, d = isqrt(q.numerator), isqrt(q.denominator)
    if n*n != q.numerator or d*d != q.denominator or n == 0:
        raise ValueError("positive rational root required")
    return Q(n, d)


def place(paths, ds, weights):
    return tuple(tuple(sum((s*weights[i]*ds[i][axis] for i, s in path.items()), Q(0))
                       for axis in (0, 1)) for path in paths)


def second(packet, paths, ds, seed, change, ratios, distances):
    """Move a free coefficient. Exhausting the budget leaves the question open."""
    j = next(i for i, t in enumerate(change) if t)
    step = seed[j]/abs(change[j])
    for _ in range(64):
        t = [a+step*b for a, b in zip(seed, change, strict=True)]
        if min(t) > 0:
            sample = place(paths, ds, t)
            try:
                verify(packet, sample, ds, ratios)
            except ValueError:
                pass
            else:
                if sorted(metric(sample)) != sorted(distances):
                    return sample
        step /= 2
    return None


def assess(packet, key, order=None):
    """Resolve directions and rank before consulting coordinates for feasibility or ratios."""
    edges = pieces(packet)
    if order is None:
        order = ratio_order(edges)
    ds, roots = propagate(packet)
    result = dict(components=roots, rotations=len(roots)-1)
    if len(roots) != 1:
        return ds, dict(result, verdict="unresolved", reason="disconnected")
    rows, paths = closure(edges, ds)
    unique, basis = solve(rows)
    result["freedom"] = len(basis)
    if coordinate_freedom(edges, ds, []) != len(basis):
        raise ValueError("dimension disagreement")

    # Only now use the separate scoring key, first to check directions and positivity.
    vectors = [vector(key[a], key[b]) for a, b in edges]
    if [angle(vectors[0], v) for v in vectors] != ds:
        raise ValueError("relative directions disagree with scoring key")
    distances = metric(key)
    seed = [positive_root(Q(norm2(v), norm2(vectors[0])*norm2(d)))
            for v, d in zip(vectors, ds, strict=True)]
    baseline = place(paths, ds, seed if basis else unique)
    if metric(baseline) != distances:
        raise ValueError("distance mismatch")
    verify(packet, baseline, ds, [])
    samples = [baseline]
    prefixes, ratios, coefficients = [], [], []
    if basis:
        alt = second(packet, paths, ds, seed, basis[0], [], distances)
        if alt is None:
            return ds, dict(result, verdict="unresolved", reason="no valid witness found")
        samples.append(alt)
    for i, j in order:
        if not basis:
            break
        square = Q(norm2(vectors[i]), norm2(vectors[j]))
        ratios.append((i, j, square))
        factor = positive_root(square*norm2(ds[j])/norm2(ds[i]))
        coefficients.append((i, j, factor))
        row = [0]*(len(edges)+1)
        row[i], row[j] = 1, -factor
        rows.append(row)
        unique, basis = solve(rows)
        if coordinate_freedom(edges, ds, coefficients) != len(basis):
            raise ValueError("ratio dimension disagreement")
        entry = dict(pair=[i, j], square=square, freedom=len(basis))
        verify(packet, baseline, ds, ratios)
        if basis:
            entry["alternative"] = second(packet, paths, ds, seed, basis[0], ratios, distances)
            if entry["alternative"] is None:
                raise ValueError("unverified residual freedom")
        elif place(paths, ds, unique) != baseline:
            raise ValueError("ratios did not recover the scoring key")
        prefixes.append(entry)
    result.update(verdict="multiple" if len(samples) == 2 else "determined", solutions=samples,
                  ratios=prefixes, sufficient_prefix=None if basis else len(prefixes))
    return ds, result
