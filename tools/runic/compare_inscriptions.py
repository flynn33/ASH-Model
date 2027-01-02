"""Replay the registered Kylver–Grumpan development comparison."""
import argparse
from datetime import datetime
from fractions import Fraction
import hashlib
from io import BytesIO
from itertools import product
import json
import math
from pathlib import Path

from .arg01 import DATA, Catalogue, Crop
from .compare_machine import MATCHES, checked_bytes, compare, validate_readers
from .reconcile import replay


def vector(a, b):
    return b[0]-a[0], b[1]-a[1]


def dot(v, w):
    return v[0]*w[0] + v[1]*w[1]


def det(v, w):
    return v[0]*w[1] - v[1]*w[0]


def direction_error(v, radius):
    length = math.hypot(*v)
    if radius >= length:
        raise ValueError("direction unresolved within radii")
    return math.asin(radius / length)


def arm_coordinates(v, w, dv, dw):
    """Complex quotient w/v in right/down axes, with a disk enclosing perturbed ratios."""
    error = direction_error(v, dv) + direction_error(w, dw)
    angle = math.atan2(abs(det(v, w)), dot(v, w))
    if min(angle, math.pi-angle) <= error:
        raise ValueError("arm side unresolved")
    z = (Fraction(dot(v, w), dot(v, v)), Fraction(det(v, w), dot(v, v)))
    bound = (dw + math.hypot(*z)*dv) / (math.hypot(*v)-dv)
    return z, bound


def three_runs(case, endpoints):
    """Require one unambiguous common junction. Never fit a missing arm."""
    g = case["geometry"]
    segments = g["segments"]
    if case["status"] != "recorded" or g["gaps"]:
        raise ValueError("uncertain visibility or gap")
    if len(segments) != 3 or len(g["contacts"]) != 1:
        raise ValueError("expected three runs and one contact")
    contact = g["contacts"][0]
    if (contact["alternatives"] != ["junction"]
            or set(contact["segments"]) != {s["id"] for s in segments}):
        raise ValueError("junction unresolved")
    apex = tuple(contact["point"])
    tips, radii = [], []
    for s in segments:
        if list(apex) not in s["ends"]:
            raise ValueError("contact is not a shared endpoint")
        i = s["ends"].index(list(apex))
        radii.append(endpoints[f"{s['id']}:{i}"][1])
        tips.append(endpoints[f"{s['id']}:{1-i}"])
    radius = max(radii)
    tips.sort(key=lambda tip: math.dist(apex, tip[0]), reverse=True)
    (foot, rf), *arms = tips
    v, dv = vector(apex, foot), radius + rf
    landmarks = {"apex": (apex, radius), "foot": (foot, rf)}
    ratios = {}
    for tip, r in arms:
        w, dw = vector(apex, tip), radius + r
        if math.hypot(*v)-dv <= math.hypot(*w)+dw:
            raise ValueError("longest stem unresolved")
        z, bound = arm_coordinates(v, w, dv, dw)
        side = "positive" if z[1] > 0 else "negative"
        if side in ratios:
            raise ValueError("arms on same side")
        ratios[side] = (z, bound)
        landmarks[side] = (tip, r)
    return landmarks, ratios


def check_pair(first, second):
    for name, (p, r) in first.items():
        q, s = second[name]
        if math.dist(p, q) > r+s:
            raise ValueError("disjoint landmark disks at " + name)


def chord_angle(tips):
    """Opposite tips in cyclic order. Do not infer connectivity from the two chords."""
    if len(tips) != 4 or len({p for p, _ in tips}) != 4:
        raise ValueError("four distinct tips required")
    (a, ra), (b, rb), (c, rc), (d, rd) = tips
    v, w = vector(a, c), vector(b, d)
    for p, q, x, y in [(a, c, b, d), (b, d, a, c)]:
        if det(vector(p, q), vector(p, x))*det(vector(p, q), vector(p, y)) >= 0:
            raise ValueError("chords do not cross internally")
    nominal = math.degrees(math.atan2(abs(det(v, w)), abs(dot(v, w))))
    delta = math.degrees(direction_error(v, ra+rc) + direction_error(w, rb+rd))
    return nominal, max(0, nominal-delta), min(90, nominal+delta)


def verify_image(path, source, items, mode):
    """Verify the public JPEG and reproduce each reader crop without JPEG metadata."""
    from PIL import Image

    data = checked_bytes(path, source["jpeg_sha256"])
    with Image.open(BytesIO(data)) as im:
        if list(im.size) != source["listed_pixels"] or im.mode != mode:
            raise ValueError("reference image frame mismatch")
        if mode == "RGB" and hashlib.sha256(im.tobytes()).hexdigest() != source["raster_rgb_sha256"]:
            raise ValueError("reference RGB raster mismatch")
        for item in items:
            crop = im.crop(item["rect_xyxy"])
            raw = crop.tobytes()
            if hashlib.sha256(raw).hexdigest() != item[mode.lower() + "_sha256"]:
                raise ValueError("crop pixels differ")
            buf = BytesIO()
            Image.frombytes(mode, crop.size, raw).save(buf, "PNG")
            if hashlib.sha256(buf.getvalue()).hexdigest() != item["crop_sha256"]:
                raise ValueError("crop PNG encoding differs")


def verify_packet(root, register, reader_data):
    frozen = json.loads(checked_bytes(root / "registration.json", register["registration_sha256"]))
    source = register["candidate_image"]
    if (frozen["forms"] != register["candidates"] or frozen["source"] != source
            or any(frozen[k] != register[k] for k in ("registered_utc", "analysis_utc", "plan_sha256"))):
        raise ValueError("registration changed")
    checked_bytes(root / "plan.md", register["plan_sha256"])
    if (root / "registered.txt").read_text().strip() != register["analysis_utc"]:
        raise ValueError("analysis time mismatch")
    verify_image(root / "original.jpg", source, register["candidates"], "RGB")
    for label in reader_data:
        folder = root / ("blind-" + label)
        for name, sha in frozen["packets"][label]["files"].items():
            checked_bytes(folder / name, sha)


def verify_orders(packet, frozen, reg):
    log = (packet / "receipts" / "received.txt").read_text().splitlines()
    orders = []
    for row in reg["readings"]:
        label = row["set"]
        if " ".join([label, row["received_utc"], row["locked_sha256"]]) not in log:
            raise ValueError("receipt log mismatch")
        raw = json.loads((packet / "receipts" / (label + ".json")).read_bytes())
        delivery = frozen["packets"][label]
        key = delivery["key"]
        order = list(key.values())
        if (list(key) != [c["crop_id"] for c in raw["cases"]] or order in orders
                or any(delivery["files"][c["crop_id"] + ".png"] != c["sha256"]
                       or key[c["crop_id"]] != next(item["form_id"] for item in reg["candidates"]
                                                   if item["crop_sha256"] == c["sha256"])
                       for c in raw["cases"])):
            raise ValueError("packet order or crop key mismatch")
        orders.append(order)


def check_register(reg, readers, prefix, forms, labels, packet=None, sizes=None):
    if reg["approved_forms"] != [] or reg["protocol"] != "ARG-01-pilot-2":
        raise ValueError("development only")
    if packet:
        frozen = json.loads(checked_bytes(packet / "registration.json", reg["registration_sha256"]))
        verify_orders(packet, frozen, reg)
    for record in readers.values():
        if datetime.fromisoformat(record["submitted_utc"]) < datetime.fromisoformat(reg["registered_utc"]):
            raise ValueError("submission predates registration")
    return validate_readers(reg, reg, readers, labels, forms,
                            packet / "receipts" if packet else None, prefix=prefix, sizes=sizes)


def evaluate_stems(records, points, labels, form):
    result = {}
    try:
        for label in labels:
            key = label, form
            result[label] = three_runs(records[key], points[key])
        check_pair(*(item[0] for item in result.values()))
    except ValueError as exc:
        return {"excluded": str(exc)}
    return {label: {side: {"coordinates": list(map(str, z)), "bound": bound}
                    for side, (z, bound) in arms.items()}
            for label, (_, arms) in result.items()}


def angles(points, form, tips):
    return {label: chord_angle([points[label, form][ref] for ref in refs]) if refs else None
            for label, refs in tips.items()}


def differences(left, right, first, second):
    """All reader pairs. A missing reading cannot be used as a zero difference."""
    output = {}
    for x, y in product(first, second):
        if "excluded" in left or "excluded" in right or left[x] is None or right[y] is None:
            output[x + y] = None
        elif isinstance(left[x], dict):
            delta = {}
            for side, arm in left[x].items():
                target = right[y][side]
                distance = math.dist(list(map(Fraction, arm["coordinates"])),
                                     list(map(Fraction, target["coordinates"])))
                bound = arm["bound"] + target["bound"]
                delta[side] = {"distance": distance, "bounds_sum": bound}
            output[x + y] = delta
        else:
            a, low_a, high_a = left[x]
            b, low_b, high_b = right[y]
            output[x + y] = [b-a, low_b-high_a, high_b-low_a]
    return output


def photos(reg, packet=None):
    kylver = json.loads(checked_bytes(DATA / "readings.json", reg["kylver_registry_sha256"]))
    atlas, points, records, _ = replay(kylver)
    catalogue = Catalogue.load()
    catalogue.validate()
    source = reg["candidate_image"]
    listed = next(row for row in catalogue.sources if row["source_id"] == "RUNOR-VG207")
    if (any(source[k] != listed[k] for k in ("source_id", "family_id", "accession"))
            or source["use"] != "development" or source["family_id"] == atlas["family_id"]
            or datetime.fromisoformat(reg["analysis_utc"]) >= datetime.fromisoformat(reg["registered_utc"])):
        raise ValueError("wrong source, family, use or registration order")
    checked_bytes(DATA / "comparison-plan.md", reg["plan_sha256"])
    readers = json.loads(checked_bytes(DATA / "grumpan.json", reg["readers_sha256"]))
    forms = {"07", "12", "17", "24"}
    if set(reg["landmarks"]) != forms or reg["outer_tips"] != {"G": None, "H": None}:
        raise ValueError("incorrect contact screen or unsupported tip assignment")
    gp = check_register(reg, readers, "VG207-R-", forms, "GH", packet)
    if packet:
        verify_packet(packet, reg, readers)
    gr = {(label, c["form_id"][-2:]): c for label, data in readers.items() for c in data["cases"]}
    tips = {}
    for labels, matches in [("AB", MATCHES), ("CD", atlas["landmarks"]["CD"])]:
        for i, label in enumerate(labels):
            tips[label] = [matches["07"][name][i] for name in
                           ("upper left", "upper right", "lower right", "lower left")]
    k07 = angles(points, "07", tips)
    g07 = angles(gp, "07", reg["outer_tips"])
    k17 = evaluate_stems(records, points, "EF", "17")
    g17 = evaluate_stems(gr, gp, "GH", "17")
    return {"partial_landmarks": {f: compare(gp, f, "GH", reg["landmarks"]) for f in sorted(forms)},
            "observations": {k+f: [case["status"], len(case["geometry"]["segments"]),
                                     len(case["geometry"]["gaps"])] for (k, f), case in gr.items()},
            "07_deg": [k07, g07], "17": [k17, g17],
            "07_change_deg": differences(k07, g07, "ABCD", "GH"),
            "17_distances": differences(k17, g17, "EF", "GH")}


def illustrations(packet=None):
    reg = json.loads((DATA / "plates.json").read_bytes())
    readers = json.loads(checked_bytes(DATA / "illustrations.json", reg["readers_sha256"]))
    forms = {"K-07", "K-17", "V-07", "V-17"}
    sizes = {f: reg["sources"][f[0]]["listed_pixels"] for f in forms}
    points = check_register(reg, readers, "", forms, "IJ", packet, sizes)
    if packet:
        frozen = json.loads(checked_bytes(packet / "registration.json", reg["registration_sha256"]))
        if (frozen["forms"] != reg["candidates"] or any(
                frozen[k] != reg[k] for k in ("scope", "registered_utc", "sources"))):
            raise ValueError("illustration registration changed")
    records = {(k, c["form_id"]): c for k, data in readers.items() for c in data["cases"]}
    k07, g07 = (angles(points, form, reg["outer_tips"][form]) for form in ("K-07", "V-07"))
    k17, g17 = (evaluate_stems(records, points, "IJ", f) for f in ("K-17", "V-17"))
    return {"07_deg": [k07, g07], "17": [k17, g17],
            "07_change_deg": differences(k07, g07, "IJ", "IJ"),
            "17_distances": differences(k17, g17, "IJ", "IJ")}


def full_frame(reg, filename):
    readers = json.loads(checked_bytes(DATA / filename, reg["readers_sha256"]))
    crops = {item["form_id"]: Crop(*item["rect_xyxy"]) for item in reg["candidates"]}
    return [crops[case["form_id"]].export_record(label, case)
            for label, data in readers.items() for case in data["cases"]]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--full-frame", action="store_true", help="export all new image-frame records")
    parser.add_argument("--packet", type=Path, help="optional private Grumpan photo packet")
    parser.add_argument("--plates", type=Path, help="optional private illustration receipts")
    parser.add_argument("--images", type=Path, nargs=3, metavar=("PHOTO", "KYLVER", "GRUMPAN"),
                        help="optional original Grumpan photo followed by the two printed rows")
    args = parser.parse_args()
    reg = json.loads((DATA / "comparison.json").read_bytes())
    if args.images:
        verify_image(args.images[0], reg["candidate_image"], reg["candidates"], "RGB")
        plates = json.loads((DATA / "plates.json").read_bytes())
        for code, path in zip("KV", args.images[1:], strict=True):
            items = [c for c in plates["candidates"] if c["form_id"].startswith(code + "-")]
            verify_image(path, plates["sources"][code], items, "L")
    result = {"photographs": photos(reg, args.packet), "illustrations": illustrations(args.plates)}
    if args.full_frame:
        plates = json.loads((DATA / "plates.json").read_bytes())
        result = {"photographs": full_frame(reg, "grumpan.json"),
                  "illustrations": full_frame(plates, "illustrations.json")}
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
