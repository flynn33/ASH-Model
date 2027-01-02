"""Exact ARG-01 rotation, reflection and subdivision checks on corrected segments."""
import argparse
from collections import Counter
from copy import deepcopy
from fractions import Fraction
import json

from . import contact_graph, subdivision
from .scale_geometry import DATA, cases, scale
from .sensitivity import PAIRS, endpoints
from .shape_measures import measure
from .slant_frames import outcomes

# (cos, sin) = (a/c, b/c). These examples test the implementation. The
# continuous rotation result comes from slant_frames, independently of this list.
FRAMES = ((1, 0, 1), (0, 1, 1), (3, 4, 5), (12, 5, 13))
SPLITS = (2, 3)
LABEL = {True: "yes", False: "no", None: "unresolved"}


def reframe(geometry, frame, mirror=False):
    """Express every saved point in rotated axes, optionally reversing the new y."""
    a, b, c = frame
    if any(type(v) is not int for v in (a, b, c)) or c <= 0 or a*a + b*b != c*c:
        raise ValueError("expected an orthogonal frame with positive denominator")

    def point(p):
        x, y = p
        return [Fraction(a*x+b*y, c), Fraction((b*x-a*y) if mirror else (a*y-b*x), c)]

    result = deepcopy(geometry)
    for s in result["segments"]:
        s["ends"] = [point(p) for p in s["ends"]]
    for gap in result["gaps"]:
        gap["ends"] = [None if p is None else point(p) for p in gap["ends"]]
    for contact in result["contacts"]:
        contact["point"] = point(contact["point"])
    return result


def split_projections(geometry, parts):
    """Return separate numeric and abstract graph views. Preserve original gaps.

    The graph attaches each old incidence to one representative of its chain.
    This is only a connectivity calculation, never a claim about contact position.
    """
    if type(parts) is not int or parts < 2:
        raise ValueError("expected at least two equal parts")
    pieces, nodes, links = [], [], []
    for run in geometry["segments"]:
        a, b = run["ends"]
        p = a
        for i in range(1, parts+1):
            t = Fraction(i, parts)
            q = [(1-t)*x + t*y for x, y in zip(a, b, strict=True)]
            pieces.append(dict(ends=[p, q]))
            name = run["id"] if i == 1 else f"{run['id']}/{i}"
            if i > 1:
                links.append(dict(segments=[nodes[-1]["id"], name], alternatives=["junction"]))
            nodes.append(dict(id=name))
            p = q
    return dict(segments=pieces), dict(segments=nodes, contacts=links + geometry["contacts"])


def triples(case):
    for run in case["geometry"]["segments"]:
        (x, y), (u, v) = run["ends"]
        yield u-x, v-y, sum(case["radii"][run["id"]])


def check_record(case):
    g = case["geometry"]
    values = measure(g)
    graph = contact_graph.analyze(g)
    row = dict(status=case["status"], gaps=len(g["gaps"]), segments=len(g["segments"]), **values)
    if case["radii"]:
        runs = list(triples(case))
        nominal = outcomes((x, y, 0) for x, y, _ in runs)
        if values["nominal_all_frames"] != (nominal == ["yes"]):
            raise ValueError("nominal sweep and doubled-direction hull disagree")
        row.update(original=LABEL[endpoints(case)["both_slants"]], all_frames=outcomes(runs))
    for a, b, c in FRAMES:
        frame = a, b, c
        direct = None
        for mirror in (False, True):
            moved = reframe(g, frame, mirror)
            inverse = frame if mirror else (a, -b, c)
            if reframe(moved, inverse, mirror) != g:
                raise ValueError("orientation round trip failed")
            if measure(moved) != values or contact_graph.analyze(moved) != graph:
                raise ValueError("shape or connectivity changed under orthogonal transform")
            if case["radii"]:
                answer = LABEL[endpoints(dict(case, geometry=moved))["both_slants"]]
                if answer not in row["all_frames"]:
                    raise ValueError("sweep missed a frame")
                if not mirror:
                    direct = answer
                if answer != direct or (a*b == 0 and answer != row["original"]):
                    raise ValueError("mirror or quarter turn changed both-slants decision")
                if frame == (3, 4, 5) and not mirror:
                    row["example_frame"] = answer

    if measure(scale(g, "7/3", (11, -5))) != values:
        raise ValueError("scale or translation changed nominal measurements")
    for n in SPLITS:
        numeric, schematic = split_projections(g, n)
        if measure(numeric) != values or contact_graph.analyze(schematic) != graph:
            raise ValueError("shape or connectivity changed after exact subdivision")
        if case["radii"]:
            split = subdivision.analyze(case, n)
            if split["inherited"] != row["original"]:
                raise ValueError("inherited verdict changed")
            row[f"split_{n}"] = split
    return row


def audit():
    records, inputs = cases()
    rows = {k: check_record(case) for k, case in records.items()}
    readings = {k: row for k, row in rows.items() if "original" in row}
    counts = Counter(" / ".join(row["all_frames"]) for row in readings.values())
    split_totals = {}
    for n in SPLITS:
        checks = [r[f"split_{n}"] for r in readings.values()]
        split_totals[str(n)] = dict(
            children=sum(c["children"] for c in checks),
            inherited=Counter(c["inherited"] for c in checks),
            independent=Counter(c["independent"] for c in checks),
            lost_signs=sum(c["lost_signs"] for c in checks))
    pairs = {}
    for a, b in PAIRS:
        left, right = [{k.split("/")[1] for k in readings if k.startswith(r + "/")} for r in (a, b)]
        if not left or left != right:
            raise ValueError("unpaired forms in packet")
        for form in sorted(left):
            first, second = (readings[r + "/" + form] for r in (a, b))
            pairs[a + b + "/" + form] = {
                name: first[name] == second[name] for name in ("direction", "hull")}
    if len(pairs)*2 != len(readings):
        raise ValueError("missing reader pair")
    summary = dict(
        records=len(rows), readings=len(readings), orientation_replays=2*len(FRAMES)*len(rows),
        nominal_all_frames=sum(r["nominal_all_frames"] for r in readings.values()),
        sweep=dict(sorted(counts.items())), subdivision=split_totals,
        exact_pair_matches={f: [k for k, row in pairs.items() if row[f]] for f in ("direction", "hull")})
    return dict(use="ARG-01 development only", inputs_sha256=inputs, frames=FRAMES,
                summary=summary, records=rows, same_packet_pairs=pairs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--case", help="inspect one record, for example C/G88-A-09")
    args = parser.parse_args()
    if args.case is not None:
        records, _ = cases()
        if args.case not in records:
            parser.error("unknown case, see python -m tools.runic.scale_geometry --list")
        result = check_record(records[args.case])
    else:
        result = audit()
    output = json.dumps(result, indent=2, default=str) + "\n"
    if args.check:
        if (DATA / "invariance.json").read_text(encoding="utf-8") != output:
            raise SystemExit("invariance.json differs from replay")
        print(f"Verified {result['summary']['records']} records and {len(result['same_packet_pairs'])} pairs")
    else:
        print(output, end="")


if __name__ == "__main__":
    main()
