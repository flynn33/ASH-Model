"""ARG-22. Match exact turn sequences without pooling alternatives as observations."""
from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import combinations, pairwise, permutations, product
import json

from ..angles.controls import BRANCHES
from ..angles.sectors import cycle
from .arg21 import Graph, drawings, variants
from .paths import Routes, profile
from .release import STUDIES, cli, encode, table


def pattern(key):
    return " ".join((f"{a}>{b}" if a else "") + f"({d},{s})" for a, b, d, s in key)


def checks(graph, expected):
    for name, variant in variants(graph):
        routes = Routes(variant)
        received = {p: routes.describe(p) for p in routes.extract()}
        if profile(received) != expected:
            raise ValueError(f"false separation under {name}")


def evidence(graph, routes, rows):
    points = sorted(routes.near)
    ids = {p: i for i, p in enumerate(points)}
    occurrences = []
    for i, (path, item) in enumerate(rows.items()):
        item["id"] = i
        occurrences.append(dict(item, key=pattern(item["key"]), shape=pattern(item["shape"]),
                                vertices=[ids[x] for x in path],
                                pieces=[routes.links[e] for e in pairwise(path)],
                                rays=[routes.near[a][b] for a, b in pairwise(path)]))
    metrics = routes.symmetries()
    sym = dict(permutations=[[ids[m[p]] for p in points] for m in metrics],
               primary=list(routes.matches(rows, metrics, "key")),
               shape_only=list(routes.matches(rows, metrics, "shape")))
    # Straight pairs guarantee supplements. Two through lines also force vertical-angle ties.
    facts = {}
    for v in routes.sectors:
        opposite = sum((a, v) in routes.opposite for a in routes.near[v]) // 2
        facts[ids[v]] = dict(full_turn=True, supplements=opposite > 0, vertical=opposite >= 2,
                             blocked_turns=len(routes.near[v])*(len(routes.near[v])-2)
                             if v in graph.free else 0)
    data = dict(vertices=points, runs=[[ids[p] for p in run] for run in graph.runs],
                free=sorted(ids[p] for p in graph.free), local_identities=facts,
                paths=occurrences)
    return data, sym


def compare(left, right):
    """Inputs map assignments to sets, with None denoting unresolved."""
    groups = left, right
    if not all(groups):
        raise ValueError("missing assignment list")
    known = [[v for v in group.values() if v is not None] for group in groups]
    a, b = (set().union(*values) for values in known)
    unknown = any(None in g.values() for g in groups)
    possible = a & b
    robust = set() if unknown else set.intersection(*known[0], *known[1])
    if any(not union and None not in g.values() for union, g in zip((a, b), groups)):
        label = "empty"
    elif unknown:
        label = "unresolved"
    elif robust:
        label = "positive"
    elif not possible and all(all(values) for values in known):
        label = "negative"
    else:
        label = "conditional"
    cases = [(k, j, left[k] & right[j]) for k, j in product(left, right)
             if left[k] is not None and right[j] is not None]
    witnesses = {}
    for key in sorted(possible):
        yes = next((i, j) for i, j, common in cases if key in common)
        no = next(((i, j) for i, j, common in cases if key not in common), None)
        if no:
            witnesses[key] = dict(with_match=yes, without_match=no)
    return dict(label=label, robust=sorted(robust), possible=sorted(possible),
                left_only=sorted(a-b), right_only=sorted(b-a),
                graph_dependent=bool(witnesses), witnesses=witnesses,
                resolved=len(cases), unresolved=len(left)*len(right)-len(cases))


def pair_table(groups, data):
    for a, b in combinations(sorted(groups), 2):
        row = dict(left=a, right=b)
        for prefix, field in (("", "key"), ("shape_", "shape")):
            def alternatives(pos):
                return {k: None if data[k] is None else
                        {r[field] for r in data[k]["paths"] if r["kind"] == "2"}
                        for k in groups[pos]}
            result = compare(alternatives(a), alternatives(b))
            for key, value in result.items():
                row[prefix + key] = encode(value).strip() if isinstance(value, (list, dict)) else value
        yield row


def frequencies(groups, data):
    counts = defaultdict(Counter)
    for position, assignments in sorted(groups.items()):
        for name in assignments:
            if data[name] is None:
                continue
            for row in data[name]["paths"]:
                for field in ("key", "shape"):
                    counts[row["kind"], field, row[field]][position] += 1
    return [dict(kind=k, field=f, pattern=key, positions=len(values), by_position=values)
            for (k, f, key), values in sorted(counts.items())]


def frame(order):
    side = tuple((Q(0), Q(y)) for y in range(0, 13, 2))
    corners = (side[0], (Q(4), Q(0)), (Q(4), Q(12)), side[-1])
    branches = tuple((p, (p[0]+x, p[1]+y))
                     for p, (x, y) in zip(side[1:-1], order, strict=True))
    return Graph((side, *pairwise(corners), *branches))


def controls():
    local = set()
    all_counts = defaultdict(dict)
    inventories = defaultdict(set)
    matched = Counter()
    classes = {}
    for i, word in enumerate(permutations(BRANCHES)):
        graph = frame(word)
        routes = Routes(graph)
        local.add(tuple(sorted(cycle(gaps) for gaps in routes.sectors.values())))
        rows = routes.records()
        # Each pair of the seven attachments (two corners included) can be
        # joined along the long side. The other three sides each give one path.
        if sum(r["kind"] == "2" for r in rows.values()) != 7*6//2+3:
            raise ValueError("frame support count differs")
        if not i:
            checks(graph, profile(rows))
            flipped = list(word)
            flipped[1] = (word[1][0], -word[1][1])
            edited = Routes(frame(flipped))
            local.add(tuple(sorted(cycle(gaps) for gaps in edited.sectors.values())))
            result = profile(edited.records())
            if result == profile(rows):
                raise ValueError("local tilt control failed")
        symmetries = routes.symmetries()
        for j, row in enumerate(rows.values()):
            row["id"] = j
        # The side with the five attachments is unique. Its endpoints may
        # only remain fixed or swap by a reflection of the full frame.
        reflected = tuple((x, -y) for x, y in word[::-1])
        classes[i] = (min(word, reflected), profile(rows))
        for field in ("key", "shape"):
            counts = Counter((r["kind"], pattern(r[field])) for r in rows.values())
            for (kind, key), n in counts.items():
                all_counts[field, kind, key][i] = n
            for kind in ("2", "3", "cycle"):
                inventories[field, kind].add(tuple(sorted((k, n) for (t, k), n in counts.items()
                                                         if t == kind)))
            for match in routes.matches(rows, symmetries, field):
                overlap = "shared" if match["common_edges"] else "disjoint"
                matched[field, match["explanation"], overlap] += 1
    if len(local) != 1 or i != 119:
        raise ValueError("expected one inventory and 120 orders")
    tied = []
    similar = 0
    for i, j in combinations(classes, 2):
        reference, desc = classes[i]
        other, target = classes[j]
        if reference == other:
            if desc != target:
                raise ValueError("equivalent orderings separated")
            similar += 1
        elif desc == target:
            tied.append((i, j))
    summary = dict(local=local.pop(), local_tilt_changes=True,
                   similarities=similar, false_ties=tied,
                   profiles={f"{f}/{k}": len(v) for (f, k), v in sorted(inventories.items())},
                   imposed_matches={"/".join(k): n for k, n in sorted(matched.items())})
    table_rows = [dict(field=f, kind=k, pattern=key, orders=len(by_id),
                       repeated_in=sum(n > 1 for n in by_id.values()),
                       multiplicities=" ".join(str(by_id.get(index, 0)) for index in range(120)))
                  for (f, k, key), by_id in sorted(all_counts.items())]
    return summary, table_rows


def check_links(links, routes, rows):
    """A single-piece connector must recover ARG-21 after orienting the incoming ray."""
    expected = set()
    for link in links:
        a, b = (tuple(map(Q, link[key])) for key in ("a", "b"))
        if routes.links[a, b][0] != link["run"]+1 or link["switch"] != [
                a not in routes.free, b not in routes.free]:
            raise ValueError("link permissions or index changed")
        for obs in link["observations"]:
            v, w = (tuple(map(Q, obs[key])) for key in ("v", "w"))
            path = (v, a, b, w)
            if not all(link["switch"]):
                if min(path, path[::-1]) in rows:
                    raise ValueError("switched at a free crossing")
                continue
            observed = routes.describe(path)
            x, y = obs["q1"]
            if ([t[2:] for t in observed["turns"]] != [(-x, y), tuple(obs["q2"])] or
                    observed["bearing"] != tuple(-x for x in obs["direct"])):
                raise ValueError("inconsistent signed link")
            expected.add(min(path, path[::-1]))
    if expected != {p for p, row in rows.items() if len(p) == 4 and row["kind"] == "2"}:
        raise ValueError("missing or extra one-piece connection")


def report(results, groups, data, syms, control, orders):
    counts = Counter(row["label"] for row in results)
    shape = Counter(row["shape_label"] for row in results)
    matches = [m for info in syms.values() if info for m in info["primary"]]
    details = []
    for pos, names in sorted(groups.items()):
        graphs = [data[k]["paths"] for k in names if data[k]]
        totals = [" / ".join(str(sum(r["kind"] == kind for r in g)) for g in graphs)
                  for kind in ("2", "3", "cycle")]
        details.append(f"| {pos} | {len(graphs)} | {len(names)-len(graphs)} | "
                       + " | ".join(totals) + " |")
    eligible = ", ".join(f'{r["left"]}–{r["right"]}' for r in results
                         if r["label"] in ("positive", "negative"))
    two = [r for r in orders if r["kind"] == "2" and r["field"] == "key"]
    reference = control["similarities"]
    ties = control["false_ties"]
    return f"""# ARG-22 · Repeated turns on shared runs

[Protocol](protocol.md) · [All pairs](recurrences.csv) · [Paths](paths.json) · [Symmetries](symmetries.json) · [Controls](order-controls.csv)

**Only {eligible or "none"} meets the eligibility rules across all alternatives.**
The two drawings share no exact two-turn pattern. All resolved comparisons also
lack a shared pattern, including the partial evidence for 09. Its three unresolved
assignments prevent a definitive comparison. The other 27 pairs remain unscored.

| Decision across 28 pairs | With contact roles | Angles alone |
|---|---:|---:|
| Robust match | {counts["positive"]} | {shape["positive"]} |
| Eligible without a match | {counts["negative"]} | {shape["negative"]} |
| At least one confirmed empty position | {counts["empty"]} | {shape["empty"]} |
| Unresolved | {counts["unresolved"]} | {shape["unresolved"]} |
| Conditional | {counts["conditional"]} | {shape["conditional"]} |

Only the role-sensitive comparison supplies labels to ARG-24. There is no
positive pair to compare against the single negative.

## Why the graph matters

At 24, joining the crossing allows two extra two-turn paths and two extra
three-turn paths. The two new exits are along the two rays of the other line.
The geometry is unchanged. At 22 the fourth edge returns to the start, so the
full tour appears once under simple cycles.

| Position | Complete | Unresolved | Two turns | Three turns | Simple cycles |
|---|---:|---:|---|---|---|
{chr(10).join(details)}

Slash-separated counts are per complete assignment in the order listed in `paths.json`.
Repeated readings and alternatives contribute one position. The count of repeated
role-sensitive patterns within individual assignments is {len(matches)}. This includes
{sum(bool(m["symmetries"]) for m in matches)} pairs related by a whole-drawing symmetry and
{sum(bool(m["common_edges"]) for m in matches)} pairs sharing an edge.

## Constructed order check

All 120 permutations have one unordered inventory of local sectors. Each ordering
admits 24 two-turn paths. The five attachments and two corners on the long side
give 21 endpoint pairs. The other three sides each give one path. These produce
**{control["profiles"]["key/2"]} distinct multisets of role-sensitive two-turn patterns**
and {control["profiles"]["shape/2"]} when roles are dropped.
Of {len(two)} role-sensitive two-turn patterns, {sum(r["orders"] == 120 for r in two)}
are present in every permutation. A whole reflection preserves the profile.
Reversing only the vertical tilt of branch two in the initial order changes the profile.
That diagnostic is separate from the 120 permutations.

**The patterns still lose order information.** As a descriptive check, compare
the complete path inventory against the two possible frame correspondences
from ARG-20. The unique side with five attachments can only keep its
orientation or reverse it together with all five tilts. Among 7,140 pairs,
{reference} are equivalent and all of these tie. Another {len(ties)} pairs tie
without being equivalent. For example, order 0 and order 16 interchange the
two pairs of slanting branches while keeping the first branch horizontal.
The ambiguity remains when three-turn paths and cycles are included.
See `false_ties` in the control summary for every such pair.

All control matches belong to the constructed frame. The space-separated entries
in the multiplicity field in `order-controls.csv` follow Python permutations of the fixed ARG-20 branch
order, starting at zero. Each entry counts occurrences in that ordering.
`orders` counts orderings with any occurrence, `repeated_in` counts those with
at least two. The control summary in `paths.json` separates edge overlap and symmetry.

## Reading and checking the files

A path uses the shortest window around the first and last nonzero turns, retaining all
straight passages in between. Return to the start ends traversal. Simple cycles are
listed separately with one start and traversal. A role describes a ray at a turn.
Degree two is a bend, an opposite ray gives a through line and other rays are branches.
Every turn stores incoming and outgoing roles followed by the primitive signed dot and
determinant. To align a path to its key, reverse traversal if indicated, reflect the
whole sequence if indicated, then rotate a cycle by the recorded offset. Vertices,
path IDs and symmetry IDs start at zero. Piece indices are one-based run and span.
The vertex lists in `symmetries.json` map to the same local indices in `paths.json`.

A robust key occurs in every assignment of both drawings. Possible and unique lists
use the union of resolved cases only. Negative labels require nonempty support in
every assignment on both sides with no shared pattern. A confirmed empty side rules
out an eligible comparison even when the other side has unknowns. An unresolved
assignment has null evidence. No missing path is completed by inference.

Machine checks use independent edge traversal and the cosine rule with signed triangle
area. Each one-piece connector is checked against ARG-21. Products of turns reproduce
the terminal bearing, including one full turn for each simple cycle. Opposite angles,
supplements, sector sums and closed-path turning sums are geometric identities.
They receive no independent recurrence credit.

Translation cancels in endpoint differences. Uniform scaling and rotation multiply
both entries of each angle key by the same positive factor. Reflection flips every
determinant together. Reversing a path exchanges its roles, reverses the turn order
and flips signs. Redundant subdivisions disappear before extraction. All complete
graphs and a control frame passed the registered transformation checks.

Run `python3.12 -m tools.runic.geometry.arg22 --check` from repository root.
Use `--rebuild NEW_DIRECTORY` for a fresh copy.
"""


def build():
    links = json.loads((STUDIES/"ARG-21/linked-turns.json").read_bytes())
    graphs = drawings()
    groups, data, syms = defaultdict(list), {}, {}
    if graphs.keys() != links.keys():
        raise ValueError("assignment lists differ")
    for name, graph in graphs.items():
        groups[name.split(":")[0][-2:]].append(name)
        if graph is None:
            if links[name] is not None:
                raise ValueError("resolved link on an unresolved graph")
            data[name] = syms[name] = None
            continue
        routes = Routes(graph)
        rows = routes.records()
        check_links(links[name], routes, rows)
        checks(graph, profile(rows))
        data[name], syms[name] = evidence(graph, routes, rows)
    results = list(pair_table(groups, data))
    if len(results) != 28:
        raise ValueError("require all eight positions")
    control, orders = controls()
    paths = dict(positions=groups, drawings=data, patterns=frequencies(groups, data),
                 order_controls=control)
    return {"paths.json": encode(paths), "recurrences.csv": table(results),
            "symmetries.json": encode(syms), "order-controls.csv": table(orders),
            "README.md": report(results, groups, data, syms, control, orders)}


if __name__ == "__main__":
    cli(22, build)
