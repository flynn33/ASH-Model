"""Synthetic ARG-13 stroke incidence in the unsigned eight-color quotient."""
from itertools import product
import json

from .arg02 import ORIGIN, TIPS, controls, point, rays
from .arg03 import digest
from ash_model import adinkra


def reference():
    """Keep canonical quotient vertex IDs and display colors one-based."""
    vertices = adinkra.quotient_vertices()
    even, odd = [[v.identifier for v in vertices if v.parity == p] for p in (0, 1)]
    if len(even) != 8 or len(odd) != 8 or set(even+odd) != set(range(16)):
        raise ValueError("invalid quotient partition")
    iso = adinkra.quotient_matrix_isomorphism()
    if not iso["valid"]:
        raise ValueError("matrix color permutation failed")
    edges = [[a, b, c+1] for a, b, c in adinkra.quotient_edges()]
    cyclic = [[a, b, (i+j) % 8+1] for i, a in enumerate(even) for j, b in enumerate(odd)]
    return dict(even=even, odd=odd, edges=edges, cyclic=cyclic,
                matrix_colors=iso["color_permutation_one_based"])


def _target(ref, name):
    """Require a complete simple bipartite graph with one edge per color at each vertex."""
    even, odd = set(ref["even"]), set(ref["odd"])
    if len(even) != 8 or len(odd) != 8 or even | odd != set(range(16)):
        raise ValueError("invalid target partition")
    lookup = [{} for _ in range(16)]
    for a, b, c in ref[name]:
        if (any(type(x) is not int for x in (a, b, c)) or c not in range(1, 9)
                or not ((a in even and b in odd) or (a in odd and b in even))
                or c in lookup[a] or c in lookup[b]):
            raise ValueError("invalid target coloring")
        lookup[a][c], lookup[b][c] = b, a
    if any(set(row.values()) != (odd if i in even else even) for i, row in enumerate(lookup)):
        raise ValueError("incomplete target coloring")
    return lookup


def graph(segments, colors):
    """Identify matching endpoints only. Interior crossings do not split edges."""
    index, edges = {}, []
    for run, c in zip(segments, colors, strict=True):
        a, b = map(point, run)
        edges.append([index.setdefault(a, len(index)), index.setdefault(b, len(index)), c])
    return edges


def star(lines):
    tips = sorted(rays(lines), key=TIPS.index)
    return graph([(ORIGIN, tip) for tip in tips], [TIPS.index(tip)+1 for tip in tips])


def _adjacency(edges):
    neighbors = {}
    for a, b, c in edges:
        if (any(type(v) is not int or v < 0 for v in (a, b)) or a == b
                or c is not None and (type(c) is not int or c not in range(1, 9))):
            raise ValueError("invalid source edge")
        if b in neighbors.setdefault(a, {}):
            raise ValueError("repeated source edge")
        neighbors[a][b] = c
        neighbors.setdefault(b, {})[a] = c
    if not neighbors or set(neighbors) != set(range(len(neighbors))):
        raise ValueError("expected contiguous vertex indices and nonempty graph")
    return neighbors


def _components(adj):
    """Assign local parity. Each connected component admits either orientation."""
    seen, parts = set(), []
    for root in range(len(adj)):
        if root in seen:
            continue
        parity = {root: 0}
        queue = [root]
        for u in queue:
            for v in adj[u]:
                if v not in parity:
                    parity[v] = 1-parity[u]
                    queue.append(v)
                elif parity[v] == parity[u]:
                    return None
        seen.update(parity)
        parts.append(parity)
    return parts


def _uncolored(parts, ref):
    sides = ref["even"], ref["odd"]
    for flips in product((0, 1), repeat=len(parts)):
        bins = [], []
        for part, flip in zip(parts, flips, strict=True):
            for v, p in part.items():
                bins[p ^ flip].append(v)
        if max(map(len, bins)) <= 8:
            return {v: side[i] for side, vertices in zip(sides, bins) for i, v in enumerate(vertices)}
    return None


def _colored(parts, adj, target, used=frozenset()):
    """One root image forces an entire component by unique target colors."""
    if not parts:
        return {}
    root = next(iter(parts[0]))
    for image in range(16):
        if image in used:
            continue
        mapping = {root: image}
        for u in parts[0]:  # breadth-first order
            for v, color in adj[u].items():
                mapping.setdefault(v, target[mapping[u]][color])
        taken = set(mapping.values())
        if len(taken) != len(mapping) or taken & used:
            continue
        if any(mapping[v] != target[mapping[u]][c] for u in parts[0] for v, c in adj[u].items()):
            continue
        rest = _colored(parts[1:], adj, target, used | taken)
        if rest is not None:
            return {**mapping, **rest}
    return None


def valid(edges, image, ref, *, colored=True, name="edges"):
    """Replay all constraints directly against the target edge list."""
    n = len(_adjacency(edges))
    if (len(image) != n or any(type(x) is not int or x not in range(16) for x in image)
            or len(set(image)) != n):
        return False
    lookup = {tuple(sorted((a, b))): c for a, b, c in ref[name]}
    for a, b, c in edges:
        u, v = sorted((image[a], image[b]))
        if ((u in ref["even"]) == (v in ref["even"]) or (u, v) not in lookup
                or colored and lookup[u, v] != c):
            return False
    return True


def solve(edges, ref, *, colored=True, name="edges"):
    target = _target(ref, name)
    adj = _adjacency(edges)
    parts = _components(adj)
    if not parts:
        return "odd cycle"
    if len(adj) > 16 or (mapping := _uncolored(parts, ref)) is None:
        return "partition capacity"
    if colored:
        if any(c is None for _, _, c in edges):
            return "missing color"
        if any(len(set(row.values())) < len(row) for row in adj.values()):
            return "repeated incident color"
        mapping = _colored(parts, adj, target)
        if mapping is None:
            return "no colored injection"
    image = [mapping[i] for i in range(len(adj))]
    if not valid(edges, image, ref, colored=colored, name=name):
        raise ValueError("invalid embedding witness")
    return image


def audit():
    ref = reference()
    examples = {
        "repeated_color": [[0, 1, 1], [0, 2, 1]],
        "odd_cycle": [[0, 1, 1], [1, 2, 2], [2, 0, 3]],
        "capacity": [[0, i, i % 8 + 1] for i in range(1, 10)],
        "missing": [[0, 1, None]],
    }

    def compare(edges):
        return dict(source=edges, colored=solve(edges, ref), uncolored=solve(edges, ref, colored=False),
                    cyclic=solve(edges, ref, name="cyclic"))

    rows = {key: compare(star(lines)) for key, lines in controls().items()}
    counts = {}
    for mode in ("colored", "uncolored", "cyclic"):
        results = [r[mode] for r in rows.values()]
        counts[mode] = dict(tested=sum(v != "missing color" for v in results),
                            fit=sum(isinstance(v, list) for v in results))
    return dict(target=dict(even=ref["even"], odd=ref["odd"], edges=len(ref["edges"]),
                            matrix_colors=ref["matrix_colors"], sha256=digest(ref),
                            cyclic_rule="one plus even and odd rank sum modulo eight, zero-based ranks"),
                counts=counts, mappings=rows, diagnostics={k: compare(v) for k, v in examples.items()})


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))
