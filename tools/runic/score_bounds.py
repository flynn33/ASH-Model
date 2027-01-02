"""ARG-01 endpoint uncertainty and score comparisons on corrected straight runs."""
import argparse
from collections import Counter
from fractions import Fraction
import json

from . import direction_bounds, hull_bounds, kylver_witness, printed_hull
from .scale_geometry import DATA, cases
from .score_paths import SCORES, attained, bend_06, fit_segments, placements
from .sensitivity import PAIRS
from .shape_measures import measure

ENCLOSURES = {"direction": direction_bounds.bounds, "hull": hull_bounds.bounds}


def comparisons(readings):
    """Keep paired packets, repeated views, distinct objects and drawings apart."""
    seen = set()
    for a, b in PAIRS:
        first, second = [{k.split("/")[1] for k in readings if k.startswith(x + "/")} for x in (a, b)]
        if not first or first != second:
            raise ValueError("incomplete reader pair")
        for form in sorted(first):
            left, right = a + "/" + form, b + "/" + form
            seen.update((left, right))
            yield "same_packet", left, right
    if seen != set(readings):
        raise ValueError("unpaired reading")

    for pos in ("07", "12", "17", "24"):
        for a in "GH":
            for b in "KL":
                yield "second_view", a + "/VG207-R-" + pos, b + "/VG207-R-" + pos
    for pos, readers in (("07", "ABCD"), ("17", "EF"), ("24", "EF")):
        for a in readers:
            for b in "GHKL":
                yield "objects_" + pos, a + "/G88-A-" + pos, b + "/VG207-R-" + pos
    for pos in ("07", "17"):
        for a in "IJ":
            for b in "IJ":
                yield "drawings_" + pos, a + "/K-" + pos, b + "/V-" + pos


def summarize(case, samples, refinement=None):
    g = case["geometry"]
    row = dict(source=case["source"], status=case["status"], gaps=len(g["gaps"]),
               segments=len(g["segments"]), placements=len(samples))
    for i, name in enumerate(SCORES):
        outer = ENCLOSURES[name](case)
        general = outer
        if name == "hull" and refinement is not None:
            # 8 * double area - 3 * diameter² is bounded away from zero.
            cut = Fraction(3, 8) + Fraction(refinement["bound"], 8*refinement["diameter_squared_upper"])
            if refinement["limit"] == "upper":
                outer = outer[0], min(cut, outer[1])
            else:
                outer = max(cut, outer[0]), outer[1]
        values = {k: pair[i] for k, pair in samples.items()}
        examples = [min(values, key=values.get), max(values, key=values.get)]
        inner = [values[k] for k in examples]
        if not outer[0] <= inner[0] <= values[0] <= inner[1] <= outer[1]:
            raise ValueError(f"{name} enclosure failed")
        row[name] = dict(nominal=values[0], outer=outer, attained=inner, examples=examples)
        if general != outer:
            row[name]["general_outer"] = general
    return row


def compare(first, second):
    """Classify a single score. Touching outer intervals cannot certify separation."""
    a, b = first["outer"], second["outer"]
    if max(a[0], b[0]) > min(a[1], b[1]):
        return "separated"
    u, v = first["attained"], second["attained"]
    if max(u[0], v[0]) <= min(u[1], v[1]):
        return "attainable"
    return "unresolved"


def joint(first, second):
    """Look for a common pair of exact scores on the same two placements."""
    lookup = {}
    for j, values in second.items():
        lookup.setdefault(values, j)
    for i, values in first.items():
        if values in lookup:
            return [i, lookup[values]]
    return None


def _summary(pairs):
    return dict(pairs=len(pairs), **{
        name: dict(sorted(Counter(p[name] for p in pairs.values()).items()))
        for name in (*SCORES, "joint")})


def extra_placements(readings):
    """Supplement the scalar paths with explicit same-packet constructions."""
    extra = {k: ("kylver07", g) for k, g in kylver_witness.witness(readings).items()}
    for key in ("C/G88-A-06", "D/G88-A-06"):
        extra[key] = ("kylver06", bend_06(key, readings[key]))

    # Numeric overlay is meaningful only within the same packet and crop.
    packets = {}
    for group, a, b in comparisons(readings):
        if group != "same_packet":
            continue
        source = readings[a]["source"]
        if source not in packets:
            raw = json.loads((DATA / source).read_text(encoding="utf-8"))
            packets[source] = {r + "/" + c["form_id"]: c["sha256"]
                               for r, packet in raw.get("readers", raw).items() for c in packet["cases"]}
        if source != readings[b]["source"] or packets[source][a] != packets[source][b]:
            raise ValueError("different crops in same packet")
        for key, other in ((a, b), (b, a)):
            g = fit_segments(readings[key], readings[other])
            if g is not None:
                extra.setdefault(key, ("partner", g))
    return extra


def audit():
    records, hashes = cases()
    readings = {k: c for k, c in records.items() if c["radii"]}
    proof = printed_hull.certificate(records)
    examples = extra_placements(readings)
    rows, samples = {}, {}
    for key, case in readings.items():
        samples[key] = attained(case)
        rows[key] = summarize(case, samples[key], proof["records"].get(key))
        if key in examples:
            # Standalone common placements do not extend the scalar paths.
            label, g = examples[key]
            values = measure(g)
            samples[key][label] = tuple(values[n] for n in SCORES)
            if not all(rows[key][n]["outer"][0] <= values[n] <= rows[key][n]["outer"][1]
                       for n in SCORES):
                raise ValueError("extra placement outside enclosure")

    groups, clear = {}, {}
    for group, a, b in comparisons(readings):
        key = a + " | " + b
        result = {n: compare(rows[a][n], rows[b][n]) for n in SCORES}
        indices = joint(samples[a], samples[b])
        if indices is not None:
            if "separated" in result.values():
                raise ValueError("common placement contradicts a separation")
            result.update(direction="attainable", hull="attainable",
                          joint="attainable", examples=indices)
        else:
            result["joint"] = "separated" if "separated" in result.values() else "unresolved"
        groups.setdefault(group, {})[key] = result
        if group == "same_packet" and all(rows[k]["status"] == "recorded" and
                                          not rows[k]["gaps"] for k in (a, b)):
            clear[key] = result

    return dict(use="ARG-01 exploratory endpoint scores only", inputs_sha256=hashes,
                excluded_without_radii=sorted(records.keys() - readings.keys()),
                summary={k: _summary(g) for k, g in groups.items()},
                recorded_gap_free_pairs=list(clear), printed_supplement=proof,
                records=rows, comparisons=groups)


def example(key, index, records):
    if index in {"kylver06", "kylver07", "partner"}:
        label, g = extra_placements({k: v for k, v in records.items() if v["radii"]})[key]
        if index != label:
            raise ValueError("incorrect placement label")
        return g
    for i, g in placements(records[key]):
        if str(i) == index:
            return g
    raise ValueError("unknown or inadmissible placement")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--case", help="show score bounds for one reading")
    parser.add_argument("--move", help="with --case show a numbered placement, kylver06, kylver07 or partner")
    args = parser.parse_args()
    if args.move is not None and not args.case:
        parser.error("--move requires --case")
    if args.case:
        records = cases()[0]
        case = records.get(args.case)
        if not case or not case["radii"]:
            parser.error("expected a reading with endpoint radii")
        if args.move is None:
            result = summarize(case, attained(case), printed_hull.certificate(records)["records"].get(args.case))
        else:
            try:
                g = example(args.case, args.move, records)
            except (KeyError, ValueError) as error:
                parser.error(f"cannot replay placement {args.move} for {args.case} ({error})")
            result = dict(geometry=g, scores=measure(g))
    else:
        result = audit()
    output = json.dumps(result, default=str, indent=2) + "\n"
    if args.check:
        if (DATA / "bounds.json").read_text(encoding="utf-8") != output:
            raise SystemExit("bounds.json differs from replay")
        total = sum(s["pairs"] for s in result["summary"].values())
        print(f"Verified {len(result['records'])} readings and {total} comparisons")
    else:
        print(output, end="")


if __name__ == "__main__":
    main()
