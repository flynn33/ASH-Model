"""Replay the Kylver development readings, source-pixel probes and grid audit."""
import argparse
from datetime import datetime
from fractions import Fraction
from itertools import combinations, product
import json
from pathlib import Path

from .arg01 import DATA, Crop, require_unique
from .compare_machine import MATCHES, checked_bytes, compare, load_cases, scale_test, validate_readers

SCREENS = {"CD": {"01", "06", "07", "09", "10", "11", "20"},
           "EF": {"17", "22", "23", "24"}}


def phase_audit(points):
    """Area of common grid offsets losing at least one distinct endpoint."""
    vertices = sorted({p for p, _ in points.values()})
    if len(vertices) < 2 or any(type(v) is not int for p in vertices for v in p):
        raise ValueError("expected distinct integer pixel positions")
    separation = min(max(abs(x-u), abs(y-v))
                     for (x, y), (u, v) in combinations(vertices, 2))
    # A Euclidean error disk bounds either coordinate by its radius. Use the
    # largest radius at a repeated endpoint. Nearby disks can give a zero bound.
    radii = {p: max(r for v, r in points.values() if v == p) for p in vertices}
    lower = min(max(abs(x-u), abs(y-v)) - radii[x, y] - radii[u, v]
                for (x, y), (u, v) in combinations(vertices, 2))
    results = {}
    for q in (4, 8, 16, 32):
        # Each half-open phase tile is 1/q by 1/q. Every vertex uses the same offset.
        collisions = total = 0
        for i, j in product(range(q), repeat=2):
            count = len({((x+i)//q, (y+j)//q) for x, y in vertices})
            collisions += count < len(vertices)
            total += count
        if bool(collisions) != (q > separation):
            raise ValueError("grid enumeration disagrees with separation bound")
        results[str(q)] = {"collision": str(Fraction(collisions, q*q)),
                           "expected_distinct": str(Fraction(total, q*q))}
    return {"min_separation_px": separation, "separation_lower_bound_px": max(0, lower),
            "phases": results}


def probes(original):
    """Return one nearest pixel per row. The gap probe never enters the geometry."""
    def trace(label, form, ids, first, last):
        segments = [s["ends"] for s in original[label, form]["geometry"]["segments"]
                    if s["id"] in ids]
        if not ids:
            segments = [original[label, form]["geometry"]["gaps"][0]["ends"]]
        coords = []
        for y in range(first, last+1):
            xs = {x + Fraction((y-a)*(u-x), b-a) for (x, a), (u, b) in segments
                  if min(a, b) <= y <= max(a, b)}
            if len(xs) != 1:
                raise ValueError("ambiguous or missing probe position")
            coords.append((round(xs.pop()), y))
        return coords

    return {
        "01-row69": [(x, 69) for x in range(80, 87)],
        "01-row70": [(x, 70) for x in range(79, 85)],
        "01-spur": trace("A", "01", ["s9"], 65, 77),
        "01-arm": trace("A", "01", ["s8"], 68, 71),
        "01-gap": trace("B", "01", [], 68, 71),
        "07-A": trace("A", "07", ["s2"], 34, 115),
        "07-B": trace("B", "07", ["s3", "s4"], 34, 115),
        "11-tip": trace("A", "11", ["s1"], 30, 35),
        "11-A": trace("A", "11", ["s1"], 36, 175),
        "11-B": trace("B", "11", ["s1", "s2"], 36, 175),
    }


def pixel_counts(samples, coordinates):
    if (samples.keys() != coordinates.keys()
            or any(len(samples[k]) != len(rows) for k, rows in coordinates.items())
            or any(type(v) is not int or not 0 <= v <= 765 for row in samples.values() for v in row)):
        raise ValueError("invalid pixel probe data")
    return {k: [sum(v < 3*t for v in row) for t in range(50, 101, 10)]
            for k, row in samples.items()}


def cases_by_id(readers):
    return {(label, case["form_id"][-2:]): case
            for label, reader in readers.items() for case in reader["cases"]}


def verify_packet(root, registry, labels, coordinates, samples):
    """Optional private replay. Recover crop positions by key and verify the actual RGB bytes."""
    import hashlib
    from PIL import Image

    batch = registry["followup"]["batches"][labels]
    folder = root / labels
    source = registry["candidate_image"]
    frozen = json.loads(checked_bytes(folder / "registration.json", batch["registration_sha256"]))
    if (frozen["source"] != source or frozen["forms"] != batch["candidates"]
            or frozen["registered_utc"] != batch["registered_utc"]):
        raise ValueError("private registration mismatch")
    checked_bytes(root / "curator" / source["original_url"].split("/")[-1],
                  source["registered_image_sha256"])
    with Image.open(root / "curator" / "raster.png") as raster:
        if (raster.mode != "RGB" or list(raster.size) != source["listed_pixels"]
                or hashlib.sha256(raster.tobytes()).hexdigest() != source["raster_rgb_sha256"]):
            raise ValueError("reference raster mismatch")
        crops = {}
        for item in batch["candidates"]:
            img = raster.crop(item["rect_xyxy"])
            if hashlib.sha256(img.tobytes()).hexdigest() != item["rgb_sha256"]:
                raise ValueError("incorrect crop pixels")
            crops[item["form_id"]] = img
        for name, points in coordinates.items():
            if "G88-A-" + name[:2] not in crops:
                continue
            crop = crops["G88-A-" + name[:2]]
            if samples[name] != [sum(crop.getpixel(p)) for p in points]:
                raise ValueError("probe differs from reference crop")
        for label in labels:
            packet = frozen["packets"][label]
            reader_dir = folder / ("blind-" + label)
            for name, digest in packet["files"].items():
                checked_bytes(reader_dir / name, digest)
            raw = json.loads((folder / "receipts" / (label + ".json")).read_bytes())
            if [case["crop_id"] for case in raw["cases"]] != list(packet["key"]):
                raise ValueError("unexpected packet order")
            for case in raw["cases"]:
                cid = case["crop_id"]
                expected = crops[packet["key"][cid]]
                path = reader_dir / (cid + ".png")
                checked_bytes(path, case["sha256"])
                with Image.open(path) as image:
                    if (image.size != expected.size or image.mode != "RGB"
                            or image.tobytes() != expected.tobytes()):
                        raise ValueError("packet differs from reference crop")


def replay(registry, packet=None):
    batch = registry["followup"]
    atlas = json.loads(checked_bytes(DATA / "atlas.json", batch["atlas_sha256"]))
    if (atlas["source_id"] != registry["source_id"] or atlas["family_id"] != registry["family_id"]
            or atlas["use"] != registry["use"] or atlas["use"] != "development"
            or atlas["approved_forms"] or atlas["original_export_sha256"] != registry["machine_export_sha256"]):
        raise ValueError("wrong scope or original export")
    batches = batch["batches"]
    if set(batches) != set(SCREENS) or set(atlas["readers"]) != set("CDEF"):
        raise ValueError("unexpected screen or reader")
    logs = registry["readings"] + [r for screen in batches.values() for r in screen["readings"]]
    require_unique(logs, ("set", "reader_id", "locked_sha256"))
    cases = load_cases(registry)
    for labels, forms in SCREENS.items():
        screen = batches[labels]
        readers = {label: atlas["readers"][label] for label in labels}
        receipts = packet / labels / "receipts" if packet else None
        cases.update(validate_readers(registry, screen, readers, labels, forms, receipts))
        for reader in readers.values():
            submitted = datetime.fromisoformat(reader["submitted_utc"])
            if submitted < datetime.fromisoformat(screen["registered_utc"]):
                raise ValueError("submission predates registration")
    items = {item["form_id"]: item for item in batches["CD"]["candidates"]}
    for item in registry["candidates"]:
        registered = items[item["form_id"]]
        if any(item[k] != registered[k] for k in ("rect_xyxy", "crop_sha256")):
            raise ValueError("changed original crop")
    original = cases_by_id(json.loads((DATA / "machine.json").read_bytes()))
    coords = probes(original)
    samples = json.loads(checked_bytes(DATA / "probes.json", batch["probes_sha256"]))
    counts = pixel_counts(samples, coords)
    if packet:
        for labels in SCREENS:
            verify_packet(packet, registry, labels, coords, samples)
    return atlas, cases, original | cases_by_id(atlas["readers"]), counts


def full_frame(registry, records):
    crops = {item["form_id"]: Crop(*item["rect_xyxy"])
             for screen in registry["followup"]["batches"].values() for item in screen["candidates"]}
    return [crops[case["form_id"]].export_record(label, case)
            for (label, _), case in sorted(records.items())]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--packet", type=Path, help="verify extracted private follow-up receipts and pixels")
    parser.add_argument("--full-frame", action="store_true", help="emit the reversible image-frame export")
    args = parser.parse_args()
    registry = json.loads((DATA / "readings.json").read_bytes())
    atlas, cases, records, counts = replay(registry, args.packet)
    exported = full_frame(registry, records)
    if args.full_frame:
        print(json.dumps(exported, indent=2))
        return
    matches = atlas["landmarks"]
    print(json.dumps({
        "transformed_records": len(exported),
        "landmarks": {labels: {f: compare(cases, f, labels, pairs) for f in sorted(pairs)}
                      for labels, pairs in {"AB": MATCHES, **matches}.items()},
        "dark_pixel_counts": counts,
        "scale": {r+f: {**scale_test(points), **phase_audit(points)}
                  for (r, f), points in sorted(cases.items())},
    }, indent=2))


if __name__ == "__main__":
    main()
