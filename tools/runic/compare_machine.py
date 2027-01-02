"""Reconcile named image landmarks without joining gaps or deciding topology."""
import argparse
from datetime import datetime
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path

from .arg01 import Crop, DATA, require_unique

# Curator assignments after lock. Each reference selects a segment and endpoint index.
# Do not score every split as a new landmark.
MATCHES = {
    "01": {
        "cap left": ("s1:0", "s4:0"), "cap right": ("s3:1", "s4:1"),
        "stem top contact": ("s2:0", "s1:0"), "upper fork": ("s2:1", "s1:1"),
        "upper arm end": ("s4:1", "s5:1"), "lower fork": ("s5:1", "s2:1"),
        "lower arm end": ("s8:1", "s7:1"), "foot": ("s6:1", "s3:1"),
    },
    "07": {
        "upper left": ("s1:0", "s1:0"), "upper right": ("s2:0", "s3:0"),
        "center": ("s1:1", "s1:1"), "lower left": ("s3:1", "s5:1"),
        "lower right": ("s4:1", "s2:1"),
    },
    "11": {"top": ("s1:0", "s1:0"), "foot": ("s1:1", "s2:1")},
}


def checked_bytes(path, digest):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"{path.name} digest mismatch")
    return data


def check_case(case, item, size):
    if case["sha256"] != item["crop_sha256"]:
        raise ValueError("crop digest mismatch")
    crop = Crop(*item["rect_xyxy"])
    crop.validate(size)
    geometry = case["geometry"]
    crop.checked_transform(case)
    require_unique(case["support"], ("id",))
    support = {s["id"]: s for s in case["support"]}
    if not support or set(support) != {s["id"] for s in geometry["segments"]}:
        raise ValueError("missing or unmatched support")
    if not all(case[key] for key in ("zoom", "display_adjustments", "orientation", "notes")):
        raise ValueError("missing display record")
    if case["status"] not in ("recorded", "uncertain") or case["increment_px"] != 1:
        raise ValueError("unexpected pilot status or increment")
    points = {}
    for s in geometry["segments"]:
        record = support[s["id"]]
        for i, (p, radius, evidence) in enumerate(zip(
                s["ends"], record["radii_px"], record["endpoint_evidence"], strict=True)):
            if type(radius) not in (int, float) or not math.isfinite(radius) or radius < 0 or not evidence:
                raise ValueError("missing evidence or invalid radius")
            points[f"{s['id']}:{i}"] = (tuple(p), radius)
    return points


def load_cases(registry, receipts=None):
    readers = json.loads(checked_bytes(DATA / "machine.json", registry["machine_export_sha256"]))
    return validate_readers(registry, registry, readers, "AB", set(MATCHES), receipts)


def validate_readers(registry, batch, readers, labels, forms, receipts=None, *, prefix="G88-A-", sizes=None):
    require_unique(batch["candidates"], ("form_id", "crop_sha256"))
    items = {c["crop_sha256"]: c for c in batch["candidates"]}
    expected = {prefix + key for key in forms}
    if {item["form_id"] for item in items.values()} != expected:
        raise ValueError("incomplete crop register")
    logs = batch["readings"]
    require_unique(logs, ("reader_id", "set", "locked_sha256"))
    if set(readers) != set(labels) or {entry["set"] for entry in logs} != set(labels):
        raise ValueError("expected two readers")
    cases = {}
    for entry in logs:
        label = entry["set"]
        data = readers[label]
        if (entry["kind"] != "machine" or data["set"] != label
                or entry["reader_id"] != data["reader_id"] or data["protocol"] != registry["protocol"]
                or not data["prior_exposure"] or not data["viewer_and_version"]
                or datetime.fromisoformat(data["submitted_utc"]) > datetime.fromisoformat(entry["received_utc"])):
            raise ValueError("invalid machine receipt")
        if receipts is not None:
            raw = json.loads(checked_bytes(receipts / f"{label}.json", entry["locked_sha256"]))
            if label in ("A", "B", "L"):
                # Keep raw provider attribution in the private receipt.
                _, viewer, versions = raw["viewer_and_version"].partition("tools.view_image")
                if not viewer:
                    raise ValueError("missing viewer information")
                raw["viewer_and_version"] = "Machine reader, " + viewer + versions
            for case in raw["cases"]:
                del case["crop_id"]
                case["form_id"] = items[case["sha256"]]["form_id"]
            raw["cases"].sort(key=lambda c: c["form_id"])
            if raw != data:
                raise ValueError("export differs from locked submission")
        require_unique(data["cases"], ("form_id",))
        if {c["form_id"] for c in data["cases"]} != expected:
            raise ValueError("incomplete set of forms")
        for case in data["cases"]:
            item = items[case["sha256"]]
            if item["form_id"] != case["form_id"]:
                raise ValueError("form and crop disagree")
            size = sizes[case["form_id"]] if sizes else registry["candidate_image"]["listed_pixels"]
            cases[label, case["form_id"].removeprefix(prefix)] = check_case(case, item, size)
    return cases


def compare(cases, form, labels="AB", matches=MATCHES):
    result = {}
    for name, (a, b) in matches[form].items():
        p, r = cases[labels[0], form][a]
        q, s = cases[labels[1], form][b]
        distance = math.dist(p, q)
        result[name] = {"distance_px": round(distance, 6), "sum_radii_px": r+s,
                        "overlap": distance <= r+s}
    return result


def acute(points, reader_index):
    def endpoint(name):
        return points[MATCHES["07"][name][reader_index]][0]

    def tilt(start, end):
        x, y = endpoint(start)
        u, v = endpoint(end)
        return math.degrees(math.atan2(u-x, v-y))

    diff = abs(tilt("upper left", "lower right") - tilt("upper right", "lower left"))
    return round(min(diff, 180-diff), 6)


def scale_test(points):
    """Check the entire ordered endpoint configuration, then round to a pixel grid."""
    vertices = sorted({p for p, _ in points.values()})
    xs, ys = zip(*vertices)
    span = max(max(xs)-min(xs), max(ys)-min(ys))
    if not span:
        raise ValueError("zero span")
    losses = {}
    for k in (Fraction(1, 1000), Fraction(1, 16), Fraction(1, 8), Fraction(1, 4),
              Fraction(1, 2), Fraction(7, 3), Fraction(1000)):
        scaled = [(k*x + 13, k*y - 5) for x, y in vertices]
        u, v = zip(*scaled)
        size = max(max(u)-min(u), max(v)-min(v))
        for (x, y), (a, b) in zip(vertices, scaled, strict=True):
            if (a-min(u))*span != (x-min(xs))*size or (b-min(v))*span != (y-min(ys))*size:
                raise ValueError("normalized endpoints changed")
        grid = {(round(k*x), round(k*y)) for x, y in vertices}
        losses[str(k)] = len(vertices) - len(grid)
    return {"distinct_endpoints": len(vertices), "merged_after_rounding": losses}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--receipts", type=Path, help="optional private directory with A.json and B.json")
    args = parser.parse_args()
    cases = load_cases(json.loads((DATA / "readings.json").read_bytes()), args.receipts)
    print(json.dumps({
        "landmarks": {form: compare(cases, form) for form in MATCHES},
        "acute_deg_07": {r: acute(cases[r, "07"], i) for i, r in enumerate("AB")},
        "scaling": {r + form: scale_test(cases[r, form]) for r, form in sorted(cases)},
    }, indent=2))


if __name__ == "__main__":
    main()
