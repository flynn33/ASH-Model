"""ARG-01 development screen at fixed scale. No state or orbit calculations."""
import argparse
from collections import Counter
from fractions import Fraction
import json

from . import contact_graph, tiwaz_sensitivity
from .scale_geometry import DATA, cases

PAIRS = ("AB", "CD", "EF", "GH", "IJ", "KL")
FEATURES = ("aspect", "both_slants", "has_wide", "segment_count", "component_count", "connected")


def segment(ends, radii):
    """Classify the entire closed displacement disk, independent of endpoint order."""
    (x, y), (u, v) = ends
    dx, dy = u - x, v - y
    a, b = abs(dx), abs(dy)
    if dx == dy == 0 or len(radii) != 2 or min(radii) < 0:
        raise ValueError("expected distinct endpoints and two nonnegative radii")
    r = sum(radii)
    axis = slant = None
    if (a - b)**2 > 2*r*r:
        axis = "wide" if a > b else "tall"
    if min(a, b) > r:
        slant = "positive" if dx*dy > 0 else "negative"
    return dict(axis=axis, slant=slant, length_squared=a*a + b*b,
                radius_sum=r, nonzero=a*a + b*b > r*r)


def longer(first, second):
    """Test sqrt(A) > sqrt(B) + R by two strict rational inequalities."""
    a, b = first["length_squared"], second["length_squared"]
    r = first["radius_sum"] + second["radius_sum"]
    excess = a - b - r*r
    return excess > 0 and excess*excess > 4*b*r*r


def span_bounds(points):
    """Enclose one coordinate span over all endpoint placements in the disks."""
    low = max(x - r for x, r in points) - min(x + r for x, r in points)
    high = max(x + r for x, r in points) - min(x - r for x, r in points)
    return max(0, low), high


def endpoints(case):
    g, radii = case["geometry"], case["radii"]
    if not radii or set(radii) != {s["id"] for s in g["segments"]}:
        raise ValueError("endpoint radii required for every segment")
    runs = {s["id"]: segment(s["ends"], radii[s["id"]]) for s in g["segments"]}
    if len(runs) != len(g["segments"]):
        raise ValueError("duplicate segment ID")
    points = [(p, r) for s in g["segments"]
              for p, r in zip(s["ends"], radii[s["id"]], strict=True)]
    width, height = [span_bounds([(p[i], r) for p, r in points]) for i in (0, 1)]
    aspect = "tall" if height[0] > width[1] else "wide" if width[0] > height[1] else None
    # Local segment IDs only identify the winner within a single reading.
    winner = next((k for k, s in runs.items() if s["nonzero"] and
                   all(longer(s, t) for j, t in runs.items() if j != k)), None)
    axes = {s["axis"] for s in runs.values()}
    slants = {s["slant"] for s in runs.values()}
    wide = True if "wide" in axes else False if axes == {"tall"} else None
    both = None
    if {"positive", "negative"} <= slants:
        both = True
    elif len(runs) == 1 or None not in slants:
        both = False
    return dict(aspect=aspect, has_wide=wide, both_slants=both, longest=winner,
                span_bounds=dict(width=width, height=height), segments=runs)


def compare(a, b):
    if a is None or b is None:
        return "unresolved"
    return "same" if a == b else "different"


def readings(records, bounds):
    results = {}
    for key, case in records.items():
        values = bounds[key]
        graph = contact_graph.analyze(case["geometry"])
        counts = graph["counts"]
        results[key] = dict(status=case["status"], gaps=len(case["geometry"]["gaps"]),
                            segment_count=len(values["segments"]),
                            aspect=values["aspect"], has_wide=values["has_wide"],
                            both_slants=values["both_slants"], longest=values["longest"],
                            component_count=counts[0] if len(counts) == 1 else None,
                            connected=False if 1 not in counts else True if counts == [1] else None,
                            graph=graph)
    return results


def pair_results(rows):
    """Only compare the two readers of the same packet and form."""
    pairs = {}
    for a, b in PAIRS:
        left, right = [{key.split("/")[1] for key in rows if key.startswith(r + "/")}
                       for r in (a, b)]
        if not left or left != right:
            raise ValueError(f"unmatched submissions in {a}/{b}")
        for form in sorted(left):
            x, y = rows[a + "/" + form], rows[b + "/" + form]
            clear = all(v["status"] == "recorded" and not v["gaps"] for v in (x, y))
            pairs[a + b + "/" + form] = dict(
                recorded_without_gaps=clear,
                **{feature: compare(x[feature], y[feature]) for feature in FEATURES})
    if len(pairs)*2 != len(rows):
        raise ValueError("unpaired reading")
    return pairs


def summarize(rows, pairs):
    def distribution(values):
        return Counter("unresolved" if v is None else str(v).lower() for v in values)

    graphs = [row["graph"] for row in rows.values()]
    shared_slants = []
    for tag, pair in pairs.items():
        readers, form = tag.split("/")
        if pair["both_slants"] == "same":
            shared_slants.append(rows[readers[0] + "/" + form]["both_slants"])
    return dict(
        readings={f: distribution(row[f] for row in rows.values()) for f in FEATURES},
        paired={f: distribution(pair[f] for pair in pairs.values()) for f in FEATURES},
        paired_recorded_without_gaps={
            f: distribution(p[f] for p in pairs.values() if p["recorded_without_gaps"])
            for f in FEATURES},
        agreed_slants=distribution(shared_slants),
        strict_longest=sum(row["longest"] is not None for row in rows.values()),
        graph_totals={field: sum(g[field] for g in graphs)
                      for field in ("choices", "multiway", "assignments", "partitions")},
        readings_with_choices=sum(g["choices"] > 0 for g in graphs),
        readings_with_variable_counts=sum(len(g["counts"]) > 1 for g in graphs))


def audit():
    records, digests = cases()
    measured = {k: c for k, c in records.items()
                if c["source"] not in ("constructions.json", "correction.json")}
    bounds = {k: endpoints(c) for k, c in measured.items()}
    rows = readings(measured, bounds)
    pairs = pair_results(rows)
    segments = [(k, sid, run) for k, info in bounds.items()
                for sid, run in info["segments"].items()]
    segment_summary = {f: Counter(run[f] or "unresolved" for _, _, run in segments)
                       for f in ("axis", "slant")}
    segment_summary["zero_not_excluded"] = [f"{k}/{sid}" for k, sid, s in segments if not s["nonzero"]]
    partials, controls = {}, {}
    for key, case in records.items():
        g = case["geometry"]
        if case["source"] == "correction.json":
            run, = g["segments"]
            a, b = run["ends"]
            dx, dy = b[0] - a[0], b[1] - a[1]
            partials[key] = dict(dx_over_dy=Fraction(dx, dy), positive=dx*dy > 0,
                                 tall=abs(dy) > abs(dx))
        elif case["source"] == "constructions.json":
            controls[key] = contact_graph.analyze(g)
    return dict(use="ARG-01 development only", inputs_sha256=digests,
                segment_summary=segment_summary, summary=summarize(rows, pairs),
                tiwaz={k: tiwaz_sensitivity.analyze(measured[k]) for k in ("E/G88-A-17", "F/G88-A-17")},
                partials_without_radii=partials, grid_controls=controls, readings=rows, pairs=pairs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="verify the published sensitivity.json")
    mode.add_argument("--case", help="show one reading with segment bounds, e.g. E/G88-A-17")
    args = parser.parse_args()
    result = audit()
    if args.case is not None:
        if args.case not in result["readings"]:
            parser.error("expected a machine reading with endpoint radii")
        case = cases()[0][args.case]
        result = dict(input_id=args.case, **result["readings"][args.case],
                      bounds=endpoints(case), source=case["source"],
                      source_sha256=result["inputs_sha256"][case["source"]])
    output = json.dumps(result, indent=2, default=str) + "\n"
    if args.check:
        if (DATA / "sensitivity.json").read_text(encoding="utf-8") != output:
            raise SystemExit("sensitivity.json differs from replay")
        print(f"Verified {len(result['readings'])} readings and {len(result['pairs'])} reader pairs")
    else:
        print(output, end="")


if __name__ == "__main__":
    main()
