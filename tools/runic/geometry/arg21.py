"""Linked angular observations and full-graph comparisons on fixed straight runs."""
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from fractions import Fraction as Q
from functools import cached_property
from itertools import combinations, pairwise, product
import json

from ..angles.sectors import angle, contacts, sectors, vector
from ..junction_order import Drawing, Run, distance2, fraction, point
from .release import STUDIES, cli, encode, table, verify

PLANS = STUDIES.parent / "plans"
DIRECTIONS = ((1, 2), (-1, 2), (3, 4), (-3, 4), (0, 1))


@dataclass(frozen=True)
class Graph:
    """A free crossing is a geometric point on two runs, with no path switch."""
    runs: tuple
    free: frozenset = frozenset()

    def __post_init__(self):
        if not self.runs:
            raise ValueError("empty graph")
        for i, run in enumerate(self.runs):
            Run(run, (i,))
        for p, rays in self.rays.items():
            if len(rays) > 1:
                sectors(rays)
        if any(p not in self.rays or len(self.rays[p]) != 4 or
               sum(p in r[1:-1] for r in self.runs) != 2 for p in self.free):
            raise ValueError("unsupported crossing")

    @cached_property
    def rays(self):
        out = defaultdict(dict)
        for run in self.runs:
            for a, b in pairwise(run):
                if b in out[a]:
                    raise ValueError("duplicate edge")
                out[a][b] = vector(a, b)
                out[b][a] = vector(b, a)
        return dict(out)

    @cached_property
    def graph(self):
        return Drawing(tuple(Run(r, (i,)) for i, r in enumerate(self.runs)))


def source():
    verify(21)
    return json.loads((STUDIES/"ARG-15/witnesses.json").read_bytes())["readings"]


def run_rows():
    result = defaultdict(list)
    with (STUDIES/"ARG-15/runs.csv").open(encoding="utf8", newline="") as stream:
        for row in csv.DictReader(stream):
            if "G88" in row["drawing"]:
                result[row["drawing"]+":"+row["variant"]].append(row)
    return result


def drawings():
    raw, rows, out = source(), run_rows(), {}
    for name, record in raw.items():
        marks = record["placement"]["contacts"]
        for alt in record["alternatives"]:
            key = name + ":" + ("-".join(alt["choices"]) or "none")
            if alt["status"] != "constructed":
                out[key] = None
                continue
            crosses = {point(m["point"]): m["segments"]
                       for m, c in zip(marks, alt["choices"], strict=True) if c == "crossing"}
            runs = []
            for row in rows[key]:
                r = list(map(point, json.loads(row["points"])))
                r.extend(p for p, ids in crosses.items() if set(ids) & set(json.loads(row["sources"])))
                a, b = r[0], point(json.loads(row["points"])[-1])
                runs.append(tuple(sorted(r, key=lambda p: fraction(a, p, b))))
            out[key] = Graph(tuple(runs), frozenset(crosses))
    if set(rows) != {k for k in out if out[k]} or (len(raw), len(rows), len(out)) != (15, 17, 24):
        raise ValueError("incomplete assignment inventory")
    return out


def transform(g, fn):
    return Graph(tuple(tuple(fn(*p) for p in r) for r in g.runs),
                 frozenset(fn(*p) for p in g.free))


def variants(g):
    for f in json.loads((PLANS/"geometry-inputs.json").read_bytes())["uniform_scale_factors"]:
        yield f, transform(g, lambda x, y: (Q(f)*x, Q(f)*y))
    yield "shift", transform(g, lambda x, y: (x+3, y-7))
    yield "rotate", transform(g, lambda x, y: (Q(3*x-4*y, 5), Q(4*x+3*y, 5)))
    yield "reflect", transform(g, lambda x, y: (-x, y))
    yield "reverse", Graph(tuple(r[::-1] for r in g.runs), g.free)
    split = []
    for r in g.runs:
        a, b = r[:2]
        mid = tuple(Q(x+y, 2) for x, y in zip(a, b, strict=True))
        split.append((a, mid, *r[1:]))
    degree = Counter(p for r in split for e in pairwise(r) for p in e)
    reduced = tuple(tuple(p for p in r if degree[p] != 2 or p in (r[0], r[-1])) for r in split)
    yield "subdivision", Graph(reduced, g.free)


def square(q):
    a, b = q
    return angle((a, -b), (a, b))


def observe(a, b, v, w):
    u, x, y = vector(a, b), vector(a, v), vector(b, w)
    first, second, direct = angle(u, x), angle(u, y), angle(x, y)
    lines = square(first), square(second)
    if angle(first, second) != direct or angle(*lines) != square(direct):
        raise ValueError("inconsistent linked directions")
    return dict(v=v, w=w, q1=first, q2=second, direct=direct, lines=lines,
                openings=[(abs(d), abs(s)) for d, s in (first, second)],
                perpendicular=[d == 0 for d, s in (first, second)])


def links(g):
    if g is None:
        return None
    results = []
    for i, r in enumerate(g.runs):
        for a, b in pairwise(r):
            observations = [observe(a, b, v, w) for v, w in product(g.rays[a], g.rays[b])
                            if v not in r and w not in r]
            if observations:
                results.append(dict(run=i, a=a, b=b, switch=[a not in g.free, b not in g.free],
                                    observations=observations))
    return results


def match(g, h, mapping):
    """All comparisons below use this same vertex assignment."""
    m = mapping
    if {m[x] for x in g.free} != set(h.free):
        return None
    if any(tuple(m[p] for p in r) not in h.runs and tuple(m[p] for p in reversed(r)) not in h.runs
           for r in g.runs):
        return None
    scale = {Q(distance2(m[p], m[q]), distance2(p, q)) for r in g.runs for p, q in pairwise(r)}
    local, linked, global_senses = True, True, {1, -1}
    for link in links(g):
        a, b = link["a"], link["b"]
        senses = {1, -1}
        for obs in link["observations"]:
            other = observe(m[a], m[b], m[obs["v"]], m[obs["w"]])
            local &= obs["openings"] == other["openings"]
            for (x, y), q in zip(obs["lines"], other["lines"], strict=True):
                senses &= {s for s in (1, -1) if (x, s*y) == q}
            for key in ("q1", "q2"):
                x, y = obs[key]
                global_senses &= {s for s in (1, -1) if (x, s*y) == other[key]}
        linked &= bool(senses)
    return len(scale) == 1, local, linked, bool(global_senses)


FIELDS = ("relative", "local", "linked", "full", "similar")


def decision(g, h):
    if g is None or h is None:
        return {"reason": "unresolved"}
    if not links(g) or not links(h):
        return {"reason": "no link"}
    checks = [flags for m in g.graph.correspondences(h.graph)
              if (flags := match(g, h, m)) is not None]
    if not checks:
        return {"reason": "incompatible topology"}
    similar = any({m[x] for x in g.free} == set(h.free)
                  for m in g.graph.correspondences(h.graph, metric=True))
    scores = [any(col) for col in zip(*checks, strict=True)] + [similar]
    if similar and not all(scores) or scores[1:4] != sorted(scores[1:4], reverse=True):
        raise ValueError("false separation or non-nested tests")
    return dict(reason="compared", **dict(zip(FIELDS, map(int, scores), strict=True)))


def bar(i, j):
    def stave(x, direction):
        dx, dy = DIRECTIONS[direction]
        return ((x-dx, -dy), (x, 0), (x+dx, dy))
    return Graph(tuple(tuple(map(point, r)) for r in
                       (stave(0, i), stave(8, j), ((0, 0), (8, 0)))))


def orbit(key):
    opposite = (1, 0, 3, 2, 4)
    mirror = tuple(opposite[i] for i in key)
    return {key, key[::-1], mirror, mirror[::-1]}


def controls():
    family = {key: bar(*key) for key in product(range(5), repeat=2)}
    for a, b in combinations(family, 2):
        result = decision(family[a], family[b])
        local = sorted(i//2 for i in a) == sorted(i//2 for i in b)
        same = b in orbit(a)
        if tuple(result[f] for f in FIELDS) != (local, local, same, same, same):
            raise ValueError("tilt orbit disagreement")
        yield dict(group="constructed", left="%d%d" % a, right="%d%d" % b, **result)


def earlier():
    bounds = json.loads((STUDIES/"ARG-20/bounds.json").read_bytes())
    output = []
    for group in ("straight_x", "common"):
        for row in bounds[group]:
            for name, case in row["placements"].items():
                marks = [m for m in case["contacts"] if not m["subdivision"]]
                tangents = []
                for m in marks:
                    if name.endswith("24") and len(m["rays"]) != 4:
                        continue
                    p = point(m["point"])
                    vectors = [vector(p, point(case["ends"][k][int(i)]))
                               for ray in m["rays"] for k, i in [ray.split(".")]]
                    turns = {abs(Q(s, d)) for u, v in combinations(vectors, 2)
                             for d, s in [angle(u, v)] if s}
                    if turns != {Q(row["tangent"])}:
                        raise ValueError("incorrect imposed tangent")
                    tangents.append(turns.pop())
                if len(tangents) != (2 if name.endswith("09") else 1):
                    raise ValueError("missing constructed check")
                output.append(dict(family=group, reading=name, imposed=tangents))
    return output


def audit(gs):
    before = json.loads((STUDIES/"ARG-20/contacts.json").read_bytes())
    rows, stats = [], Counter()
    raw = source()
    reverse = run_rows()
    for name, item in raw.items():
        found = contacts(item["placement"])
        if json.loads(encode(found)) != before[name]["contacts"] or item["alternatives"] != before[name]["alternatives"]:
            raise ValueError("sector or assignment changed")
        stats.update(contacts=len(found), sectors=sum(len(r["sectors"]) for r in found),
                     subdivisions=sum(r["subdivision"] for r in found))
        for k in (k for k in gs if k.startswith(name+":")):
            g = gs[k]
            ids = {r["run"]: json.loads(r["sources"]) for r in reverse[k]}
            if g:
                for p in g.rays:
                    if len(g.rays[p]) > 1 and not any(r["point"] == p for r in found):
                        raise ValueError("undeclared contact")
                originals = {s["id"]: tuple(map(point, s["ends"])) for s in item["placement"]["segments"]}
                for run, sources in zip(g.runs, ids.values(), strict=True):
                    points = [p for s in sources for p in originals[s]]
                    span = [fraction(run[0], p, run[-1]) for p in points]
                    if (min(span), max(span)) != (0, 1):
                        raise ValueError("source span differs")
            for r in found or [None]:
                rows.append(dict(position=name[-2:], assignment=k, runs=encode(ids).strip(),
                                 point=encode(r["point"]).strip() if r else "",
                                 subdivision=r["subdivision"] if r else "",
                                 rays=encode(r["rays"]).strip() if r else "",
                                 sectors=encode(r["sectors"]).strip() if r else "",
                                 permission=("unresolved" if not g else "none" if not r else
                                             "straight only" if r["subdivision"] or r["point"] in g.free else "switch"),
                                 links=len(links(g)) if g else ""))
    if stats != dict(contacts=26, sectors=70, subdivisions=4):
        raise ValueError("unexpected source inventory")
    return rows


def fixed(gs):
    positions = sorted({k.split(":")[0][-2:] for k in gs})
    for a, b in combinations(positions, 2):
        cases = []
        for i, j in product(*([k for k in gs if k.split(":")[0].endswith(p)] for p in (a, b))):
            outcome = decision(gs[i], gs[j])
            cases.append(outcome)
            yield dict(group="assignment", left=i, right=j, **outcome)
        reasons = sorted({row["reason"] for row in cases})
        fields = {f: cases[0][f] for f in FIELDS if f in cases[0] and all(x == cases[0] for x in cases)}
        yield dict(group="position", left=a, right=b, reason=" | ".join(reasons), **fields)


def invariance(g):
    for label, h in variants(g):
        if links(g):
            valid = decision(g, h).get("similar")
        else:
            valid = not links(h) and any({m[p] for p in g.free} == set(h.free)
                                         for m in g.graph.correspondences(h.graph, metric=True))
        if not valid:
            raise ValueError(f"lost equivalence under {label}")


def build():
    gs = drawings()
    contacts_rows = audit(gs)
    for graph in gs.values():
        if graph:
            invariance(graph)
    for ij in product(range(5), repeat=2):
        invariance(bar(*ij))
    pairs = list(controls())
    counts = {f: sum(row[f] for row in pairs) for f in FIELDS}
    pairs.extend(fixed(gs))
    geometry = {name: links(g) for name, g in gs.items()}
    pos = [row for row in pairs if row["group"] == "position"]
    absent = sum("no link" in row["reason"] for row in pos)
    incompatible = sum("incompatible" in row["reason"] for row in pos)
    if len(pos) != 28 or absent + incompatible != 28:
        raise ValueError("review position coverage")
    report = f"""# ARG-21 · What a common direction adds

[Protocol](protocol.md) · [All pair decisions](pair-decisions.csv) · [Linked directions](linked-turns.json) · [Contact and source map](contacts.csv)

![The two crossbars differ only in one tilt](examples.svg)

Both drawings have two smaller angles of approximately 53.13°. Only the left drawing has parallel staves. A simultaneous reflection changes both tilts together. Changing one tilt can change the angle between the outer lines even when every piece keeps its length.

| Comparison of 25 constructed drawings | Ties among 300 pairs | False ties |
|---|---:|---:|
| Relative lengths alone | {counts['relative']} | {counts['relative']-counts['similar']} |
| Separate smaller openings | {counts['local']} | {counts['local']-counts['similar']} |
| Linked lines | {counts['linked']} | {counts['linked']-counts['similar']} |
| All linked rays in one frame | {counts['full']} | {counts['full']-counts['similar']} |
| Proportional squared distances | {counts['similar']} | Reference |

The common frame resolves **{counts['local']-counts['linked']}** local ties. Zero equivalent pairs separated. An independent enumeration interchanges the staves and mirrors both tilts together. These generate all possibilities because the connector is unique. The lengths agree exactly when the unordered pair of absolute tilt classes agrees in this family. Perpendicular staves carry no tilt sign.

### Fixed positions

Only 09, 22 and 24 have links, with one, four and four respectively. Among 28 position pairs, {absent} lack a link on at least one side in all completed cases. The other {incompatible} have different topology. No local tie can be tested between whole positions. Seven incomplete assignments stay unresolved. Keep the last link of 24 as a geometric observation even when switching is forbidden. The [imposed equalities](imposed.json) are controls only.

### Replay

Run `python3.12 -m tools.runic.geometry.arg21 --check` at repository root or use `--rebuild NEW_DIRECTORY`. These are machine checks. Entries in the linked table index runs from zero. The contact map numbers source runs from one, in the same order. A null list means unknown and an empty list means no link. The assignment rows retain every alternative. Only the position rows count toward the denominator.

Translation cancels in differences. Positive uniform scaling multiplies dot product and determinant by the same positive square. Rotation preserves both. Reflection flips every determinant together. Reversing the connector changes both signs before squaring. Subdivision adds only a removable straight vertex. Every constructed and completed drawing passes these tests, including the nine fixed scale factors. Direct and composed turns agree for all observations.
"""
    return {"contacts.csv": table(contacts_rows), "linked-turns.json": encode(geometry),
            "pair-decisions.csv": table(pairs), "imposed.json": encode(earlier()),
            "examples.svg": (PLANS/"linked-angles.svg").read_text(encoding="utf8"),
            "README.md": report}


if __name__ == "__main__":
    cli(21, build)
