"""Scale the saved ARG-01 straight segments using exact rational arithmetic."""
import argparse
import hashlib
import json
from collections import Counter
from copy import deepcopy
from fractions import Fraction
from itertools import combinations, combinations_with_replacement
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / "docs/ash-runic-geometry/studies/ARG-01"
READINGS = ("machine", "atlas", "grumpan", "illustrations", "lundberg")
FACTORS = tuple(map(Fraction, ("1/1000", "1/16", "1/8", "1/4", "1/2", "2", "7/3", "16", "1000")))


def number(value):
    if isinstance(value, bool):
        raise ValueError("expected a finite number")
    try:
        return Fraction(str(value))
    except (ValueError, ZeroDivisionError) as exc:
        raise ValueError(f"invalid rational number {value!r}") from exc


def positive(value):
    factor = number(value)
    if factor <= 0:
        raise ValueError("the scale factor must be positive")
    return factor


def transform(geometry, factor, offset):
    """Apply one affine map to every point, retaining all graph annotations."""
    def point(p):
        x, y = p
        return [factor * number(x) + offset[0], factor * number(y) + offset[1]]

    result = deepcopy(geometry)
    if not result["segments"]:
        raise ValueError("need at least one corrected segment")
    for segment in result["segments"]:
        a, b = segment["ends"]
        segment["ends"] = [point(a), point(b)]
        if segment["ends"][0] == segment["ends"][1]:
            raise ValueError("zero-length corrected segment")
    for contact in result["contacts"]:
        contact["point"] = point(contact["point"])
    for gap in result["gaps"]:
        gap["ends"] = [None if p is None else point(p) for p in gap["ends"]]
    return result


def scale(geometry, factor, origin=(0, 0)):
    """Dilate a copy about any fixed origin. Unknown gap ends stay unknown."""
    s = positive(factor)
    x, y = origin
    return transform(geometry, s, ((1 - s) * number(x), (1 - s) * number(y)))


def frame(geometry):
    xs, ys = zip(*((number(x), number(y)) for seg in geometry["segments"] for x, y in seg["ends"]))
    left, low = min(xs), min(ys)
    span = max(max(xs) - left, max(ys) - low)
    return (left, low), positive(span)


def normalize(geometry, radii):
    """Remove translation and size with one divisor for the entire form."""
    (left, low), span = frame(geometry)
    divisor = 1 / span
    shape = transform(geometry, divisor, (-left * divisor, -low * divisor))
    shape["units"] = "dimensionless"
    return shape, scaled_radii(radii, divisor)


def scaled_radii(radii, factor):
    return {key: [r * factor for r in pair] for key, pair in radii.items()}


def cases():
    """Return individual endpoint-preserving copies, partial runs and grid controls."""
    records, digests = {}, {}

    def read(name):
        path = DATA / (name + ".json")
        raw = path.read_bytes()
        digests[path.name] = hashlib.sha256(raw).hexdigest()
        return json.loads(raw, parse_float=Fraction)

    def add(key, name, status, axes, geometry, radii=None):
        if key in records:
            raise ValueError(f"duplicate record {key}")
        records[key] = dict(source=name + ".json", status=status, axes=axes,
                            geometry=geometry, radii=radii or {})

    for name in READINGS:
        data = read(name)
        for reader, packet in data.get("readers", data).items():
            for case in packet["cases"]:
                key = reader + "/" + case["form_id"]
                geometry = case["geometry"]
                radii = {row["id"]: row["radii_px"] for row in case["support"]}
                ids = [s["id"] for s in geometry["segments"]]
                if (len(ids) != len(set(ids)) or set(ids) != radii.keys()
                        or len(radii) != len(case["support"])
                        or any(len(pair) != 2 or min(pair) < 0 for pair in radii.values())):
                    raise ValueError(f"{key}: inconsistent endpoint support")
                add(key, name, case["status"], "x right, y down", geometry, radii)

    partial = read("correction")
    for run in partial["threshold_runs"]:
        key = f"{partial['id']}@{run['threshold']}"
        add(key, "correction", partial["status"], partial["axes"],
            dict(units=partial["units"], segments=[dict(id="s1", ends=run["ends"])],
                 contacts=[], gaps=[]))

    grid = read("constructions")
    for item in grid["examples"]:
        add("grid/" + item["label"], "constructions", grid["role"], grid["axes"],
            dict(units=grid["units"], segments=item["segments"], contacts=item["contacts"], gaps=[]))
    return records, digests


def products(geometry):
    """All segment dot products (including squared lengths) and signed determinants."""
    vectors = []
    for segment in geometry["segments"]:
        (x, y), (u, v) = segment["ends"]
        vectors.append((u - x, v - y))
    for (a, b), (c, d) in combinations_with_replacement(vectors, 2):
        yield a*c + b*d, a*d - b*c


def export(key, case, digest, factor, origin):
    s = positive(factor)
    geometry = scale(case["geometry"], s, origin)
    radii = scaled_radii(case["radii"], s)
    shape, relative = normalize(geometry, radii)
    offset = [(1 - s) * number(x) for x in origin]
    minimum, span = frame(geometry)
    restored = transform(shape, span, minimum)
    restored["units"] = geometry["units"]
    if (restored != geometry or scaled_radii(relative, span) != radii
            or scale(restored, 1/s, origin) != case["geometry"]
            or scaled_radii(radii, 1/s) != case["radii"]):
        raise ValueError(f"{key}: export round trip failed")
    return dict(input_id=key, output_id=f"{key}*{s}@{origin[0]},{origin[1]}",
                source=case["source"], source_sha256=digest,
                status=case["status"], axes=case["axes"], use="development only",
                factor=s, origin=origin, A=[[s, 0], [0, s]], b=offset, inverse_factor=1/s,
                normalization_min=minimum, normalization_span=span, round_trip_error=0,
                geometry=geometry,
                endpoint_radii=radii, normalized_geometry=shape, normalized_radii=relative)


def segment_key(geometry):
    """Only for exact coordinate comparison, ignoring segment order and endpoint order."""
    shape, _ = normalize(geometry, {})
    return sorted(sorted(s["ends"]) for s in shape["segments"])


def compare_shapes(records):
    keys = {k: segment_key(case["geometry"]) for k, case in records.items()}
    comparisons = {}
    for label, ids in (
        ("partial_variants", [k for k in keys if k.startswith("G88-A-11-C01@")]),
        ("position_17", [k for k in keys if k.endswith("-17")]),
    ):
        pairs = list(combinations(ids, 2))
        comparisons[label] = dict(ids=ids, pairs=len(pairs),
                                  equal_segments=[(a, b) for a, b in pairs if keys[a] == keys[b]])
    return comparisons


def audit(records, digests):
    counts = {}
    slopes = {}
    for key, case in records.items():
        group = counts.setdefault(case["source"], Counter())
        g, radii = case["geometry"], case["radii"]
        group.update(records=1, segments=len(g["segments"]), contacts=len(g["contacts"]),
                     gaps=len(g["gaps"]), radii=2*len(radii))
        baseline = normalize(g, radii)
        original = list(products(g))
        if case["source"] == "correction.json":
            (x, y), (u, v) = g["segments"][0]["ends"]
            slopes[key] = Fraction(u-x, v-y)
        for s in FACTORS:
            scaled = scale(g, s)
            new_radii = scaled_radii(radii, s)
            if scale(scaled, 1/s) != g or scaled_radii(new_radii, 1/s) != radii:
                raise ValueError(f"{key} at {s}: inverse failed")
            if normalize(scaled, new_radii) != baseline:
                raise ValueError(f"{key} at {s}: normalized geometry or support changed")
            if list(products(scaled)) != [(dot*s*s, det*s*s) for dot, det in original]:
                raise ValueError(f"{key} at {s}: dot product or determinant failed")
            group.update(passed=1, segment_pairs=len(original))
    return dict(use="development only", inputs_sha256=digests, factors=FACTORS,
                origin=[0, 0], counts=counts, totals=sum(counts.values(), Counter()),
                partial_dx_over_dy=slopes, coordinate_comparisons=compare_shapes(records))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="replay scaling.json")
    mode.add_argument("--list", action="store_true", help="list available record IDs")
    mode.add_argument("--case", help="export one record by ID")
    mode.add_argument("--all", action="store_true", help="export every record separately")
    parser.add_argument("--factor", type=positive, help="positive rational, e.g. 7/3")
    parser.add_argument("--origin", type=number, nargs=2, metavar=("X", "Y"))
    args = parser.parse_args()
    records, digests = cases()
    if args.case is not None or args.all:
        if args.factor is None:
            parser.error("supply --factor to export geometry")
        if not args.all and args.case not in records:
            parser.error("unknown record, see --list")
        keys = records if args.all else [args.case]
        result = {k: export(k, records[k], digests[records[k]["source"]],
                            args.factor, args.origin or (0, 0)) for k in keys}
        if not args.all:
            result = result[args.case]
    else:
        if args.factor is not None or args.origin is not None:
            parser.error("specify --case or --all for scaling")
        if args.list:
            print("\n".join(records))
            return
        result = audit(records, digests)
    output = json.dumps(result, indent=2, default=str, ensure_ascii=False) + "\n"
    if args.check:
        if (DATA / "scaling.json").read_text(encoding="utf-8") != output:
            raise SystemExit("scaling.json differs from the exact replay")
        print(f"{result['totals']['passed']} uniform scale checks passed")
    else:
        print(output, end="")


if __name__ == "__main__":
    main()
