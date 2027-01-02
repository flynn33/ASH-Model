"""Replay the second Grumpan exposure without pooling it with the first."""
import argparse
from datetime import datetime
import json
import math
from pathlib import Path

from .arg01 import DATA, Crop
from .compare_inscriptions import (
    angles, check_register, det, differences, direction_error, dot, evaluate_stems, full_frame,
    photos, vector, verify_image, verify_packet,
)
from .compare_machine import checked_bytes, compare, validate_readers
from .reconcile import cases_by_id

FORMS = {"07", "12", "17", "24"}
READERS = "KL"


def check_placement(reg, first):
    """Independently located points check the regions only, never the stroke endpoints."""
    if set(reg["placement"]) != FORMS:
        raise ValueError("incomplete placement review")
    for key, source in (("Bruxe", first), ("Lundberg", reg)):
        for item in source["candidates"]:
            x, y = reg["placement"][item["form_id"][-2:]][key]
            crop = Crop(*item["rect_xyxy"])
            crop.validate(source["candidate_image"]["listed_pixels"])
            if not (crop.left <= x < crop.right and crop.top <= y < crop.bottom):
                raise ValueError("review point outside region")


def observations(reg, points, records):
    results = {}
    for f in sorted(FORMS):
        matches = reg["landmarks"][f]
        result = {"matched": compare(points, f, READERS, reg["landmarks"])}
        for i, label in enumerate(READERS):
            case = records[label, f]
            g = case["geometry"]
            positions = points[label, f]
            selected = [positions[refs[i]][0] for refs in matches.values()]
            if len(set(selected)) != len(selected):
                raise ValueError("landmark counted twice")
            unused = sorted({p for p, _ in positions.values()} - set(selected))
            result[label] = {"status": case["status"], "runs": len(g["segments"]),
                             "gaps": len(g["gaps"]), "unpaired_xy": unused,
                             "contacts": g["contacts"]}
        results[f] = result
    return results


def corner(points, case, refs):
    """Exploratory angle of two visible rays. A common pixel does not resolve connectivity."""
    (a, ra), (b, _), (c, rc) = [points[ref] for ref in refs]
    ids = {ref.split(":")[0] for ref in refs}
    incident = {item["id"] for item in case["geometry"]["segments"] if list(b) in item["ends"]}
    if (len(ids) != 2 or not ids <= incident or refs[0].split(":")[0] == refs[2].split(":")[0]
            or len({a, b, c}) != 3):
        raise ValueError("rays must share a recorded endpoint")
    # Use the larger radius if the two incident ends carry different uncertainties.
    rb = max(r for ref, (p, r) in points.items() if p == b and ref.split(":")[0] in ids)
    u, v = vector(b, a), vector(b, c)
    angle = math.degrees(math.atan2(abs(det(u, v)), dot(u, v)))
    error = math.degrees(direction_error(u, ra+rb) + direction_error(v, rc+rb))
    return angle, max(0, angle-error), min(180, angle+error)


def turns(reg, points, records, labels):
    matches = reg["landmarks"]["24"]
    return {label: corner(points[label, "24"], records[label, "24"],
                          [matches[key][i] for key in ("left end", "turn", "upper end")])
            for i, label in enumerate(labels)}


def exploratory_turn(first, reg, points, records):
    previous = json.loads(checked_bytes(DATA / "grumpan.json", first["readers_sha256"]))
    original = validate_readers(first, first, previous, "GH", FORMS, prefix="VG207-R-")
    before = turns(first, original, cases_by_id(previous), "GH")
    after = turns(reg, points, records, READERS)
    return {"angle_deg": before | after, "change_deg": differences(before, after, "GH", READERS)}


def replay(reg, packet=None, image=None):
    first = json.loads(checked_bytes(DATA / "comparison.json", reg["first_registry_sha256"]))
    baseline = photos(first)
    old, new = first["candidate_image"], reg["candidate_image"]
    if (any(old[k] != new[k] for k in ("source_id", "family_id", "use", "accession"))
            or any(old[k] == new[k] for k in ("jpeg_sha256", "raster_rgb_sha256", "date", "url"))
            or reg["kylver_registry_sha256"] != first["kylver_registry_sha256"]
            or not (datetime.fromisoformat(reg["analysis_utc"]) < datetime.fromisoformat(new["registered_utc"])
                    < datetime.fromisoformat(reg["registered_utc"]))):
        raise ValueError("wrong family, duplicate view, changed baseline or registration order")
    checked_bytes(DATA / "second-plan.md", reg["plan_sha256"])
    check_placement(reg, first)
    readers = json.loads(checked_bytes(DATA / "lundberg.json", reg["readers_sha256"]))
    points = check_register(reg, readers, "VG207-R-", FORMS, READERS, packet)
    if packet:
        verify_packet(packet, reg, readers)
        if json.loads((packet / "source.json").read_bytes()) != new:
            raise ValueError("source metadata differs")
    if image:
        verify_image(image, new, reg["candidates"], "RGB")
    if set(reg["landmarks"]) != FORMS or reg["outer_tips"] != {"K": None, "L": None}:
        raise ValueError("incomplete review or unsupported tips")
    records = cases_by_id(readers)
    g07 = angles(points, "07", reg["outer_tips"])
    g17 = evaluate_stems(records, points, READERS, "17")
    k07, earlier07 = baseline["07_deg"]
    k17, earlier17 = baseline["17"]
    return {
        "observations": observations(reg, points, records),
        "exploratory_turn_24": exploratory_turn(first, reg, points, records),
        "07_deg": g07, "17": g17,
        "vs_kylver": {"07_change_deg": differences(k07, g07, "ABCD", READERS),
                      "17_distances": differences(k17, g17, "EF", READERS)},
        "vs_bruxe": {"07_change_deg": differences(earlier07, g07, "GH", READERS),
                     "17_distances": differences(earlier17, g17, "GH", READERS)},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--packet", type=Path, help="extracted private second-view packet")
    parser.add_argument("--image", type=Path, help="archive JPEG, for pixel verification")
    parser.add_argument("--full-frame", action="store_true", help="export original image coordinates")
    args = parser.parse_args()
    reg = json.loads((DATA / "second-view.json").read_bytes())
    result = replay(reg, args.packet, args.image)
    if args.full_frame:
        result = full_frame(reg, "lundberg.json")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
