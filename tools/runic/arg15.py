"""Replay the registered junction-order comparisons on controls and Kylver witnesses."""
import argparse
from collections import Counter
import csv
from fractions import Fraction as Q
from hashlib import sha256
import io
from itertools import combinations, pairwise, product
import json
from pathlib import Path
import re

from . import angular_controls, arg15_kylver, length
from .junction_order import Drawing, Run, compare, reduce_runs
from .scale_geometry import DATA, cases

BASE = DATA.parent / "ARG-15"
PIN = "d33366f8e5eb7c8d1dce81bc1c48e2c5c3f6c445e5c2b9867405b5d1a9fa040b"
STAGES = ("triple", "graph", "folded", "ordered", "similar")


def check_inputs():
    raw = (BASE/"protocol.md").read_bytes()
    if sha256(raw).hexdigest() != PIN:
        raise ValueError("ARG-15 protocol changed")
    for digest, name in re.findall(r"^    ([a-f0-9]{64})  ([\w.-]+)$", raw.decode(), re.M):
        if sha256((DATA/name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"input changed: {name}")


def grid(edges):
    pieces = [Run(e, (f"e{i}",)) for i, e in enumerate(edges, 1)]
    return reduce_runs(pieces, through_branches=True)


def controls():
    squares = {}
    for n in (1, 2, 3):
        for indices in combinations(range(1, 8), n):
            levels = [0, *(Q(i, 2) for i in indices), 4]
            edges = [((x, a), (x, b)) for x in (0, 4) for a, b in pairwise(levels)]
            edges.extend(((0, h), (4, h)) for h in levels)
            squares["bars-"+"".join(map(str, indices))] = grid(edges)
    digits = {"digit-"+k: grid(lines) for k, lines in angular_controls.digits().items()}
    paths = {f"step-{a}": grid(pairwise([(0, 0), (a, 0), (a, 2), (4, 2)])) for a in (1, 2, 3)}
    cross = {}
    for key, mid in (("joined", ((2, 2),)), ("free", ())):
        cross[key] = Drawing(tuple(Run(((0, h), *mid, (4, 4-h)), (f"d{i}",))
                                   for i, h in enumerate((0, 4), 1)))
    return dict(digits=digits, squares=squares, crossing=cross, steps=paths)


def control_pairs(groups):
    rows = []
    for family, drawings in groups.items():
        for a, b in combinations(drawings, 2):
            flags = compare(drawings[a], drawings[b])
            if flags[-1] and not all(flags):
                raise ValueError("equivalent drawings separated")
            rows.append(dict(family=family, left=a, right=b,
                             **dict(zip(STAGES, map(int, flags), strict=True))))
    return rows


def _dump(data):
    return json.dumps(data, default=str, ensure_ascii=False, separators=(",", ":"))


def run_table(key, variant, drawing):
    for i, run in enumerate(drawing.runs, 1):
        yield dict(drawing=key, variant=variant, run=i, sources=_dump(run.sources),
                   points=_dump(run.points), ordered=_dump(run.positions),
                   folded=_dump([min(u, 1-u) for u in run.positions]))


def witnesses(records, groups, runs):
    chosen, details = {}, {}
    placed = arg15_kylver.placements(records)
    for keys in groups.values():
        for key in keys:
            g = placed[key]
            assignments = []
            for choices, drawing in arg15_kylver.alternatives(records[key], g):
                variant = "-".join(choices) or "none"
                state = "unresolved crossing continuation"
                if drawing is not None:
                    runs.extend(run_table(key, variant, drawing))
                    state = "constructed"
                    if "crossing" not in choices:
                        chosen[key] = drawing
                assignments.append(dict(choices=choices, status=state))
            if key not in chosen:
                raise ValueError("missing simultaneous placement")
            details[key] = dict(placement=g, alternatives=assignments)
    return chosen, details


def _csv(rows):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=rows[0].keys(), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return buf.getvalue().encode()


def outputs():
    check_inputs()
    proof = length.audit()
    if json.loads((DATA/"length.json").read_bytes()) != json.loads(_dump(proof)):
        raise ValueError("length certificates differ")
    groups = proof["groups"]
    fixtures = controls()
    rows = control_pairs(fixtures)
    run_rows = [row for drawings in fixtures.values() for key, drawing in drawings.items()
                for row in run_table(key, "fixed", drawing)]
    counts = {}
    for name in fixtures:
        subset = [r for r in rows if r["family"] == name]
        counts[name] = dict(pairs=len(subset), **{k: sum(r[k] for r in subset) for k in STAGES})
    drawings, details = witnesses(cases()[0], groups, run_rows)
    repeated = []
    for pos, keys in groups.items():
        if len(keys) < 2:
            continue
        for a, b in combinations(keys, 2):
            flags = compare(drawings[a], drawings[b])
            if not all(flags):
                raise ValueError("repeat witness failed")
            rows.append(dict(family="repeat", left=a, right=b, **dict.fromkeys(STAGES, 1)))
        repeated.append(pos)
    for i, j in combinations(groups, 2):
        certificate = proof["between"][i+"-"+j]
        if (certificate["joint"] != "separated" or
                certificate["reader_pairs"] != len(groups[i])*len(groups[j])):
            raise ValueError("missing separation certificate")
        for a, b in product(groups[i], groups[j]):
            if any(compare(drawings[a], drawings[b])):
                raise ValueError("witness contradicts full-disk separation")
            rows.append(dict(family="between", left=a, right=b, **dict.fromkeys(STAGES, 0)))
    stats = Counter(a["status"] for record in details.values() for a in record["alternatives"])
    summary = dict(controls=counts, kylver=proof["summary"], simultaneous=repeated, assignments=stats)
    data = dict(summary=summary, selected="junction at every declared contact", readings=details)
    return {"runs.csv": _csv(run_rows), "comparisons.csv": _csv(rows),
            "witnesses.json": (json.dumps(data, default=str, indent=2)+"\n").encode()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--check", action="store_true")
    modes.add_argument("--rebuild", type=Path)
    args = parser.parse_args()
    files = outputs()
    if args.rebuild:
        args.rebuild.mkdir(exist_ok=False)
    for name, raw in files.items():
        if args.check:
            if (BASE/name).read_bytes() != raw:
                raise SystemExit(f"ARG-15 replay differs: {name}")
        else:
            (args.rebuild/name).write_bytes(raw)
    print(json.loads(files["witnesses.json"])["summary"])


if __name__ == "__main__":
    main()
