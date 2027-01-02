"""Exact, edge-simple angular windows and cycles on corrected straight runs."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, pairwise, permutations

from ..angles.sectors import angle, sectors, vector
from ..junction_order import distance2


def canonical(seq, closed=False):
    """One mirror and one traversal choice for the entire sequence."""
    backward = tuple((b, a, d, -s) for a, b, d, s in seq[::-1])
    candidates = []
    for reverse, turns in enumerate((seq, backward)):
        for sense in (1, -1):
            signed = tuple((a, b, d, s*sense) for a, b, d, s in turns)
            for shift in range(len(seq) if closed else 1):
                candidates.append((signed[shift:]+signed[:shift], reverse, sense < 0, shift))
    return min(candidates)


def unused(path, tip):
    """Both directions of any previously traversed piece are unavailable."""
    return all((path[-1], tip) not in ((a, b), (b, a)) for a, b in pairwise(path))


def support(path):
    """Quotient traversal, and for cycles the choice of first edge."""
    if path[0] != path[-1]:
        return min(path, path[::-1])
    ring = path[:-1]
    return min(seq[i:]+seq[:i+1] for seq in (ring, ring[::-1]) for i in range(len(ring)))


def compose(turns, target):
    """Check the terminal direction. Also count signed crossings of the +x axis."""
    x, y = 1, 0
    wind = 0
    for a, b in turns:
        u, v = angle((x, -y), (a, b))
        lower = y < 0 or (y == 0 and x < 0)
        after = v < 0 or (v == 0 and u < 0)
        wind += int(b > 0 and lower and not after) - int(b < 0 and after and not lower)
        x, y = u, v
    if (x, y) != target:
        raise ValueError("inconsistent terminal bearing")
    return wind


def quotient(p, q, r):
    """Independent turn key from adjacent chords and the cosine rule."""
    twice = distance2(p, r)-distance2(p, q)-distance2(q, r)
    area2 = 2*(p[0]*(q[1]-r[1])+q[0]*(r[1]-p[1])+r[0]*(p[1]-q[1]))
    if not twice:
        return 0, 1 if area2 > 0 else -1
    slope = Fraction(area2, twice)
    sign = 1 if twice > 0 else -1
    return sign*slope.denominator, sign*slope.numerator


class Routes:
    def __init__(self, graph):
        self.runs = graph.runs
        self.free = graph.free
        self.links = {}
        self.near = defaultdict(dict)
        self.opposite = {}
        self.sectors = {}
        self.turns = {}
        for i, run in enumerate(graph.runs, 1):
            for j, (a, b) in enumerate(pairwise(run), 1):
                if a == b or (a, b) in self.links:
                    raise ValueError("collapsed or duplicate piece")
                self.links[a, b] = self.links[b, a] = (i, j)
                self.near[a][b], self.near[b][a] = vector(a, b), vector(b, a)
        if not self.links or not self.free <= self.near.keys():
            raise ValueError("incomplete graph")
        for v, rays in self.near.items():
            if len(rays) >= 2:
                self.sectors[v] = sectors(rays)[1]
                compose(self.sectors[v], (1, 0))
            for a, b in permutations(rays, 2):
                key = angle(self.near[a][v], rays[b])
                if key == (1, 0):
                    self.opposite[a, v] = b
                    if v in self.free and self.links[a, v][0] != self.links[v, b][0]:
                        raise ValueError("free passage changes run")
                elif v not in self.free:
                    self.turns[a, v, b] = key
            if v in self.free and (len(rays) != 4 or any((a, v) not in self.opposite for a in rays)):
                raise ValueError("invalid crossing")

    def role(self, tip, v):
        if len(self.near[v]) == 2:
            return "bend"
        return "through" if (tip, v) in self.opposite else "branch"

    def extract(self):
        """Concatenate turns along each available straight ray."""
        paths = set()

        def extend(path, count):
            while path[-1] != path[0]:
                a, b = path[-2:]
                for c in self.near[b]:
                    if (a, b, c) not in self.turns or not unused(path, c):
                        continue
                    following = path + (c,)
                    if c != path[0] and count + 1 in (2, 3):
                        paths.add(support(following))
                    extend(following, count+1)
                c = self.opposite.get((a, b))
                if c is None or not unused(path, c):
                    return
                path += (c,)
            if len(set(path[:-1])) != len(path)-1:
                return
            if path[0] not in self.free or self.opposite[path[-2], path[0]] == path[1]:
                paths.add(support(path))

        for triple in self.turns:
            extend(triple, 1)
        return paths

    def replay(self):
        """Independent edge DFS. Recover all directions from the chord lengths and areas."""
        found = set()
        chords = {(a, b, c): quotient(a, b, c) for b in self.near
                  for a, c in permutations(self.near[b], 2)}
        turns = {t: k for t, k in chords.items() if k != (1, 0) and t[1] not in self.free}
        if turns != self.turns:
            raise ValueError("chord replay disagrees")
        stack = [(e, ()) for e in self.links]
        while stack:
            path, indices = stack.pop()
            a, b = path[-2:]
            if b == path[0]:
                if len(set(path)) != len(path)-1:
                    continue
                if b not in self.free or self.links[a, b][0] == self.links[b, path[1]][0]:
                    found.add(support(path))
                continue
            if len(indices) in (2, 3) and indices[0] == 1 and indices[-1] == len(path)-2:
                found.add(support(path))
            used = {self.links[piece] for piece in pairwise(path)}
            for c in self.near[b]:
                if self.links[b, c] in used:
                    continue
                if b in self.free and self.links[a, b][0] != self.links[b, c][0]:
                    continue
                extra = () if chords[a, b, c] == (1, 0) else (len(path)-1,)
                stack.append((path+(c,), indices+extra))
        return found

    def describe(self, path):
        cycle = path[0] == path[-1]
        extended = path + path[1:2] if cycle else path
        seq = []
        for a, b, c in zip(extended, extended[1:], extended[2:]):
            if self.opposite.get((a, b)) != c:
                seq.append((self.role(a, b), self.role(c, b), *self.turns[a, b, c]))
        target = angle(vector(*extended[:2]), vector(*extended[-2:]))
        winding = compose([row[2:] for row in seq], target)
        if cycle and abs(winding) != 1:
            raise ValueError("expected one complete turn for a simple cycle")
        key, rev, mirror, offset = canonical(tuple(seq), cycle)
        shape = canonical(tuple(("", "", d, s) for _, _, d, s in seq), cycle)[0]
        return dict(kind="cycle" if cycle else str(len(seq)), turns=seq, bearing=target,
                    winding=winding if cycle else None, key=key, shape=shape,
                    reverse=bool(rev), reflect=mirror, offset=offset)

    def records(self):
        paths = self.extract()
        if paths != self.replay():
            raise ValueError("incidence replay disagrees")
        return {path: self.describe(path) for path in sorted(paths)}

    def symmetries(self):
        """Enumerate metric permutations preserving adjacency and crossing status."""
        points = sorted(self.near)
        distances = {(a, b): distance2(a, b) for a in points for b in points}
        groups = defaultdict(list)
        for p in points:
            profile = sorted(distances[p, q] for q in points)
            groups[len(self.near[p]), p in self.free, tuple(profile)].append(p)
        options = {p: group for group in groups.values() for p in group}
        order = sorted(points, key=lambda p: len(options[p]))
        maps = [{}]
        for a in order:
            maps = [{**m, a: b} for m in maps for b in options[a] if b not in m.values()
                    and all(distances[p, a] == distances[q, b] and
                            ((p, a) in self.links) == ((q, b) in self.links) for p, q in m.items())]
        return maps

    def matches(self, rows, maps, field):
        for a, b in combinations(rows, 2):
            if rows[a]["kind"] != rows[b]["kind"] or rows[a][field] != rows[b][field]:
                continue
            edges = {self.links[x] for x in pairwise(a)}
            overlap = sorted(edges.intersection(self.links[x] for x in pairwise(b)))
            ids = [i for i, m in enumerate(maps) if support(tuple(m[x] for x in a)) == b]
            yield dict(left=rows[a]["id"], right=rows[b]["id"], common_edges=overlap,
                       symmetries=ids, explanation="symmetry" if ids else "additional")


def profile(rows):
    return Counter((r["kind"], r["key"], r["shape"]) for r in rows.values())
