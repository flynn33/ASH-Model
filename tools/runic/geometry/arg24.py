"""Fixed geometry predicates first. Only the second stage loads ASH arithmetic."""
from collections import Counter, defaultdict
import csv
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations, pairwise, permutations, product
import json

from ..angles.controls import INNER
from ..angles.sectors import angle, sectors, vector
from .arg21 import drawings, variants
from .arg23 import placements
from .release import STUDIES, cli, encode, table, verify

PREDICATES = ("acute bend", "obtuse bend", "perpendicular rays", "three rays with continuation",
              "three or more rays with reflex sector", "two opposite pairs",
              "distinct parallel lines", "cycle")
ORDER = tuple(range(7))
STUDY = STUDIES / "ARG-24"


def cycle_exists(g):
    # A free intersection has one vertex per incident run in the path graph.
    parent = {}

    def root(p):
        while parent.setdefault(p, p) != p:
            p = parent[p]
        return p

    for i, run in enumerate(g.runs):
        for a, b in pairwise(run):
            x, y = (root((p, i if p in g.free else None)) for p in (a, b))
            if x == y:
                return True
            parent[x] = y
    return False


def word(bits):
    if len(bits) != 8 or not set(bits) <= {0, 1}:
        raise ValueError("eight predicates required")
    return "".join(str(int(b)) for b in bits) + str(sum(bits) % 2)


def feature(g):
    if g is None:
        return None
    flags = [False]*8
    for p, rays in g.rays.items():
        pairs = [angle(u, v) for u, v in combinations(rays.values(), 2)]
        straight = pairs.count((-1, 0))
        if len(rays) == 2 and p not in g.free:
            d, s = pairs[0]
            flags[0] |= d > 0
            flags[1] |= d < 0 and s != 0
        flags[2] |= any(d == 0 for d, s in pairs)
        flags[3] |= len(rays) == 3 and straight == 1
        flags[4] |= len(rays) >= 3 and any(s < 0 for d, s in sectors(rays)[1])
        flags[5] |= straight >= 2
    for r, t in combinations(g.runs, 2):
        u, v = vector(r[0], r[-1]), vector(t[0], t[-1])
        if angle(u, v)[1] == 0 and r[0] != t[0] and angle(u, vector(r[0], t[0]))[1]:
            flags[6] = True
    flags[7] = cycle_exists(g)
    return word(flags)


def audit():
    verify(24)
    grouped = defaultdict(set)
    rows = []
    alternatives = placements(include_prefixes=True)
    for key, g in drawings().items():
        pos, w = key.split(":")[0][-2:], feature(g)
        grouped[pos].add(w)
        checks = alternatives.get(key, [])
        if g and (not checks or any(feature(h) != w for h in checks) or
                  any(feature(h) != w for _, h in variants(g))):
            raise ValueError("word changed under reconstruction or similarity")
        rows.append(dict(position=pos, assignment=key, word=w, checked_placements=len(checks)))
    resolved = {p: next(iter(ws)) for p, ws in grouped.items() if None not in ws and len(ws) == 1}
    collisions = [(a, b) for a, b in combinations(sorted(resolved), 2) if resolved[a] == resolved[b]]
    meta = dict(predicates=PREDICATES, parity="xor", positions=len(grouped),
                alternatives={k: sorted(x or "unknown" for x in ws) for k, ws in grouped.items()},
                resolved=resolved, distinct=len(set(resolved.values())), collisions=collisions,
                bit_ones=[sum(w[i] == "1" for w in resolved.values()) for i in range(9)])
    return {"feature-map.json": json.dumps(meta, indent=2)+"\n", "states.csv": table(rows)}


def freeze_check():
    for name, content in audit().items():
        if (STUDY / name).read_bytes() != content.encode():
            raise ValueError("feature audit differs from published version")
    return json.loads((STUDY/"feature-map.json").read_bytes())["resolved"]
