"""Exact recovery of relative directions, shape witnesses and ratio prefixes."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from itertools import combinations, pairwise
import json
from math import gcd

from ..junction_order import point
from .arg21 import Graph, drawings, variants
from .recover import assess, mask, metric, pieces, propagate, ratio_order
from .release import STUDIES, cli, encode, table


def chain(points):
    return Graph(tuple(pairwise(points)))


def examples():
    source = {f"step-{a}": chain([(0, 0), (a, 0), (a, 2), (4, 2)]) for a in (1, 2, 3)}
    cross = tuple(((0, h), (2, 2), (4, 4-h)) for h in (0, 4))
    source.update(free=Graph(cross, frozenset({(2, 2)})), joined=Graph(cross),
                  straight=Graph((((0, 0), (4, 0)),)))
    return source


def failures():
    loop, _ = mask(chain([(0, 0), (4, 0), (4, 3), (0, 3), (0, 0)]))
    # Change one right angle, including its local complement.
    for turn in loop["angles"][0][1]:
        turn[1] = 1
    try:
        propagate(loop)
    except ValueError as exc:
        if "conflicting paths" not in str(exc):
            raise
        contradiction = dict(packet=loop, error=str(exc))
    else:
        raise ValueError("inconsistent loop accepted")
    split, key = mask(Graph((((0, 0), (1, 0)), ((2, 0), (3, 2)))))
    _, unresolved = assess(split, key)
    if unresolved["rotations"] != 1 or unresolved["verdict"] != "unresolved":
        raise ValueError("independent rotation resolved without data")
    return dict(contradiction=contradiction, disconnected=dict(packet=split, **unresolved))


def restore(packet, points):
    return Graph(tuple(tuple(points[i] for i in run) for run in packet["runs"]),
                 frozenset(points[i] for i in packet["free"]))


def check_contacts(records, packets):
    """Match against ARG-21 up to the choice of first ray, keeping the cyclic order."""
    expected = defaultdict(dict)
    with (STUDIES/"ARG-21/contacts.csv").open(encoding="utf8", newline="") as stream:
        for row in csv.DictReader(stream):
            if row["permission"] != "unresolved" and row["point"] and row["subdivision"] == "False":
                p = point(json.loads(row["point"]))
                expected[row["assignment"]][p] = (json.loads(row["sectors"]),
                                                  row["permission"] == "straight only")
    for name, record in records.items():
        if "packet" not in record:
            continue
        packet = packets[record["packet"]]
        signature = expected[name]
        if len(signature) != len(packet["angles"]):
            raise ValueError("contact count differs from ARG-21")
        for i, ring in packet["angles"]:
            sectors, free = signature[record["key"][i]]
            actual = [turn[1:] for turn in ring]
            if free != (i in packet["free"]) or not any(
                    sectors[j:]+sectors[:j] == actual for j in range(len(sectors))):
                raise ValueError("sector or permission differs from ARG-21")


def placements(include_prefixes=False):
    """Expose only complete assignment witnesses. First entry is the normalized input."""
    out = {}
    for name, graph in drawings().items():
        if graph:
            packet, key = mask(graph)
            _, result = assess(packet, key)
            samples = list(result["solutions"])
            if include_prefixes:
                samples.extend(r["alternative"] for r in result["ratios"] if r["freedom"])
            out[name] = [restore(packet, sample) for sample in dict.fromkeys(samples)]
    return out


def invariance(graph, ds, result):
    """Carry the declared ratio order with its piece labels through endpoint reversal."""
    initial, _ = mask(graph)
    order = ratio_order(pieces(initial))

    def profile(row):
        return row["verdict"], row["freedom"], [(r["square"], r["freedom"]) for r in row["ratios"]]

    expected = profile(result)
    names = []
    for name, transformed in variants(graph):
        packet, key = mask(transformed)
        renumber = []
        for run in graph.runs:
            indices = list(range(len(renumber), len(renumber)+len(run)-1))
            renumber.extend(indices[::-1] if name == "reverse" else indices)
        ds2, check = assess(packet, key, [(renumber[i], renumber[j]) for i, j in order])
        a, b = ds2[renumber[0]]
        for k, (x, y) in enumerate(ds):
            u, v = ds2[renumber[k]]
            # Reverse every edge together. Their pairwise angles are unchanged.
            dot, det = a*u+b*v, a*v-b*u
            divisor = gcd(dot, det)
            if (dot//divisor, det//divisor) != (x, -y if name == "reflect" else y):
                raise ValueError(f"changed direction under {name}")
        if profile(check) != expected:
            raise ValueError(f"changed reconstruction under {name}")
        names.append(name)
    return names


def audit_controls(records, packets):
    steps = [records[f"step-{a}"] for a in (1, 2, 3)]
    if len({x["packet"] for x in steps}) != 1:
        raise ValueError("step packets differ")
    pairs = []
    for i, j in combinations(range(3), 2):
        left, right = steps[i], steps[j]
        a, b = metric(left["key"]), metric(right["key"])
        # Reversing a path exchanges its outer lengths. Keep the middle length fixed.
        ratios = [sorted([row["ratios"][0]["square"], 1/row["ratios"][1]["square"]])
                  for row in (left, right)]
        same = ratios[0] == ratios[1]
        if same != (a == b or a == metric(right["key"][::-1])) or same != (i == 0 and j == 2):
            raise ValueError("step ratio comparison failed")
        pairs.append(dict(steps=[i+1, j+1], same_angles=True, same_ratios=same))
    free, joined = [packets[records[name]["packet"]] for name in ("free", "joined")]
    if not free["free"] or dict(free, free=[]) != joined:
        raise ValueError("crossing permission or angle inventory changed")
    if records["straight"]["verdict"] != "determined":
        raise ValueError("straight subdivision changed the segment")
    return pairs


def figure(records, packets):
    rows = ['<svg xmlns="http://www.w3.org/2000/svg" width="840" height="534" viewBox="0 0 840 534" role="img">',
            '<title>Two solutions for each of three angle packets</title>',
            '<desc>Three fixed drawings and other possible shapes. Each pair has exactly '
            'the same relative directions and different proportions.</desc>',
            '<rect width="840" height="534" fill="#f7f6ef"/>',
            '<g fill="#173f42" font-family="Arial, sans-serif" text-anchor="middle">',
            '<text x="260" y="32" font-size="19">Corrected drawing</text>',
            '<text x="625" y="32" font-size="19">Same angles, different proportions</text>']
    for row, position in enumerate(("09", "22", "24")):
        record = next(v for k, v in records.items() if k.split(":")[0].endswith(position))
        packet = packets[record["packet"]]
        y = 48+row*160
        rows.extend([f'<path d="M20 {y}H820" stroke="#bdcdcb"/>',
                     f'<text x="54" y="{y+88}" font-size="23">{position}</text>'])
        # Return both witnesses to one display frame, retaining their shared scale.
        p, q = record["key"][:2]
        a, b = q[0]-p[0], q[1]-p[1]
        traces = []
        for witness in record["solutions"]:
            xy = [(a*x-b*z, b*x+a*z) for x, z in witness]
            xs, ys = zip(*xy)
            traces.append((xy, max(xs)-min(xs), max(ys)-min(ys)))
        scale = min(300/max(w for _, w, _ in traces), 122/max(h for _, _, h in traces))
        for i, (xy, w, h) in enumerate(traces):
            x0 = 260+i*365-(min(x for x, _ in xy)+w/2)*scale
            y0 = y+80-(min(z for _, z in xy)+h/2)*scale
            points = [(x0+scale*x, y0+scale*z) for x, z in xy]
            color = "#006c63" if i == 0 else "#b34410"
            for run in packet["runs"]:
                path = " ".join(f"{float(points[j][0]):.2f},{float(points[j][1]):.2f}" for j in run)
                rows.append(f'<polyline points="{path}" fill="none" stroke="{color}" stroke-width="3.5"/>')
            for j, (x, z) in enumerate(points):
                if j not in packet["free"]:
                    rows.append(f'<circle cx="{float(x):.2f}" cy="{float(z):.2f}" r="3.4" fill="{color}"/>')
    return "\n".join(rows+["</g>", "</svg>", ""])


def report(records):
    by_position = defaultdict(list)
    for name, row in records.items():
        by_position[name.split(":")[0][-2:]].append(row)
    totals = Counter(row["verdict"] for row in records.values())
    table_rows = []
    for position, rows in sorted(by_position.items()):
        valid = [r for r in rows if "freedom" in r]

        def values(field):
            return ", ".join(map(str, sorted({r[field] for r in valid}))) or "—"

        table_rows.append(f"| {position} | {len(valid)} | {len(rows)-len(valid)} | "
                          f"{values('freedom')} | {values('sufficient_prefix')} | {values('verdict')} |")
    total = totals["determined"] + totals["multiple"]
    return f"""# ARG-23 · What angles determine

**2 January 2027** · [Plan](../../plans/ARG-23.md) · [Protocol](protocol.md) · [Reproduction files](manifest.json)

**The angles recovered every relative direction. Only the single straight segment at 11 had a unique shape up to similarity.** For each of the other seven positions, two drawings preserve all contact angles and incidence while differing in proportions.

The machine reconstruction covered {total} complete assignments across {len(by_position)} corrected positions. The {totals["determined"]} assignments at 11 were determined and the other {totals["multiple"]} admitted multiple shapes. The remaining {totals["unresolved"]} of {len(records)} assignments lack a specified continuation at a crossing. They remain unscored. Repeated readings and graph choices are alternatives for one position.

![Three pairs of drawings with identical angles but different proportions](counterexamples.svg)

Each row uses the same orientation and scale on both sides. The right column shows alternative solutions of the angle equations. Only the left column enters as fixed input.

| Position | Complete | Unresolved | Free parameters after angles | First sufficient ratio count | Shape from angles |
|---|---:|---:|---:|---:|---|
{chr(10).join(table_rows)}

**Why closure matters.** Position 22 has four pieces. Closing the loop requires the horizontal and vertical displacements to sum to zero. These two independent equations and the removal of scale leave one free parameter. The squared length ratio of pieces 0 and 1, 2501/4489, fixes it. Position 24 has eight pieces and no such loop. Seven parameters remain, whether the crossing permits switching or continuing straight only.

At 09 the first two squared ratios compare piece 0 with pieces 1 and 4. Dividing them already gives the comparison of 1 and 4, so the third entry supplies no new constraint. This explains why four parameters require five entries **in this order**. Counts refer to the first sufficient prefix of a fixed list. There is no claim of optimality. A free parameter counts a possible continuous change after removing translation, rotation and scale. All allowed reflections act on the whole drawing.

## Calculation

1. [Anonymous packets](angle-inputs.json) retain run order, free crossing labels and cyclic sectors. Number vertices by first appearance and pieces by successive pairs in run order, starting at zero. Each ring begins at its lowest piece index. A triple gives the piece and the reduced dot and determinant pair for the turn to the next outgoing ray. A free crossing constrains both lines at the same geometric point while each path stays on its own run.
2. [Directions](directions.csv) start at (1, 0) for the first piece. Complex multiplication propagates each turn. Comparing every second route with the first checks consistency. A disconnected control leaves an unknown relative rotation. An inconsistent quadrilateral records its conflicting paths.
3. Write each piece as a positive multiple of its recovered direction. Fix the first multiple to 1 and sum along a spanning tree. Each remaining edge imposes two closure equations. Rational elimination gives the remaining freedom. A second calculation fixes the endpoints of piece zero and imposes parallelism directly on vertex coordinates. Both calculations must agree on dimension at each step.
4. Only after computing the angle-only dimension does the solver use the [separate scoring key](freedom.json). A unique solution must reproduce every squared vertex distance divided by squared diameter. Otherwise start from the known feasible placement and perturb one free coefficient, halving the change as needed. Distinct multisets of normalized distances rule out every vertex correspondence. Check every witness against all intended angles, incident rays, ordered runs, positive lengths, crossing permissions and absence of additional contacts. An unsuccessful search cannot establish uniqueness.
5. Add squared length ratios in lexicographic piece order, incident pairs first, including pieces meeting at free crossings. Positivity selects one sign for the exact ratio of coefficients after correcting for direction-vector lengths. Each prefix with residual freedom retains a second solution. The first full-rank prefix must recover the scoring key up to similarity.

## Controls and interpretation

The stepped paths with outer lengths (1, 3), (2, 2) and (3, 1) have one angle packet. With the middle piece fixed at 2, the squared outer-to-middle ratios are 1/4 and 9/4 for the two reversed paths. Both are 1 for the central step. The joined and free X differ in allowed travel. A redundant subdivision of a straight segment supplies no shape information.

Translations cancel in every displacement. Rotation and positive uniform scaling preserve all reduced angle pairs and length ratios. Reflection conjugates the directed turns together. Reversing every run relabels the pieces and reverses their directions together. Removing a straight subdivision restores the original edge. Every complete case and constructed example is replayed at the nine registered scales and under the other five transformations. The evidence file contains the scoring keys, accepted placements, prefix checks and diagnostic controls. These results describe the supplied drawings and constructed examples only.

## Reproduce

Run from the repository root with the pinned Python 3.12 environment.

~~~sh
python3.12 -m tools.runic.geometry.arg23 --check
python3.12 -m tools.runic.geometry.arg23 --rebuild ../replay23
python3.12 -m pytest tests/runic/test_arg23.py
~~~

[Driver](../../../../tools/runic/geometry/arg23.py) · [Exact solver](../../../../tools/runic/geometry/recover.py) · [Tests](../../../../tests/runic/test_arg23.py)
"""


def build():
    packets, directions, records, controls = {}, [], {}, {}
    for group, source in ((records, drawings()), (controls, examples())):
        for name, graph in source.items():
            if graph is None:
                group[name] = dict(verdict="unresolved", reason="unresolved crossing continuation")
                continue
            packet, key = mask(graph)
            opaque = sha256(encode(packet).encode()).hexdigest()
            if packets.setdefault(opaque, packet) != packet:
                raise ValueError("packet digest collision")
            ds, result = assess(packet, key)
            result.update(packet=opaque, key=key, transformations=invariance(graph, ds, result))
            group[name] = result
            for i, (x, y) in enumerate(ds):
                directions.append(dict(assignment=name, piece=i, x=x, y=y))
    check_contacts(records, packets)
    evidence = dict(assignments=records, controls=controls, step_pairs=audit_controls(controls, packets),
                    probes=failures())
    return {"angle-inputs.json": encode(dict(sorted(packets.items()))),
            "directions.csv": table(directions), "freedom.json": encode(evidence),
            "counterexamples.svg": figure(records, packets), "README.md": report(records)}


if __name__ == "__main__":
    cli(23, build)
