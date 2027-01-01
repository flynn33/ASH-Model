"""Offline checks for the ARG-01 catalogue. Textual records are not stroke data."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import re
from collections import Counter
from copy import deepcopy
from dataclasses import dataclass
from datetime import date
from itertools import groupby
from pathlib import Path
from uuid import UUID

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "docs/ash-runic-geometry/studies/ARG-01"
SYMBOLS = dict(zip("fuþarkgwhnijïpzstbemlŋdo",
                   "F U TH A R K G W H N I J IH P Z S T B E M L NG D O".split(), strict=True))
SOURCE_FIELDS = (
    "source_id object_id impression_id family_id edition_id siglum aliases accession locality "
    "province country material date_from_ce date_to_ce date_note attribution locator record_uri "
    "scope transcription evidence_basis derived_from caution rights checked"
)
# Normalization supplies labels for the two unidentified signs in Vg 207.
GAP_LABELS = {("RUNOR-VG207", 15): "z", ("RUNOR-VG207", 16): "s"}
FORM_FIELDS = "identity_id transliteration source_id form_id row_position token status geometry"


def read_table(path: Path, fields: str) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        if reader.fieldnames != fields.split():
            raise ValueError(f"{path.name}: unexpected header")
        return list(reader)


def require_unique(rows, keys):
    for key in keys:
        if len({row[key] for row in rows}) != len(rows):
            raise ValueError(f"duplicate {key}")


def parse_row(source):
    text = source["transcription"]
    basis = source["evidence_basis"]
    if basis not in {"direct_text", "lost_record", "derived_text"}:
        raise ValueError(f"invalid basis for {source['source_id']}")
    if basis == "lost_record":
        if not (text.startswith("[") and text.endswith("]")):
            raise ValueError("missing lost-record brackets")
        text = text[1:-1]
    tokens = re.findall(r"\([a-zþïŋ]\)|[a-zþïŋ-]", text)
    if "".join(tokens) != text or len(tokens) != len(SYMBOLS):
        raise ValueError(f"invalid row for {source['source_id']}")
    return tokens


@dataclass(frozen=True)
class Catalogue:
    sources: list[dict[str, str]]
    forms: list[dict[str, str]]

    @classmethod
    def load(cls, directory: Path = DATA) -> Catalogue:
        return cls(read_table(directory / "sources.csv", SOURCE_FIELDS),
                   read_table(directory / "identities.csv", FORM_FIELDS))

    def validate(self) -> None:
        if not self.sources:
            raise ValueError("empty inventory")
        for rows, fields in ((self.sources, SOURCE_FIELDS), (self.forms, FORM_FIELDS)):
            for n, row in enumerate(rows, 2):
                if row.keys() != set(fields.split()) or any(
                    not v or v != v.strip() for v in row.values()
                ):
                    raise ValueError(f"blank or malformed record at row {n} of {fields.split()[0]}")
        require_unique(self.sources, ("source_id", "object_id", "impression_id", "edition_id",
                                      "accession", "locator", "record_uri"))
        require_unique(self.forms, ("form_id",))
        sources = {s["source_id"]: s for s in self.sources}
        if {r["source_id"] for r in self.forms} != sources.keys():
            raise ValueError("unlinked source or form")
        for source_id, source in sources.items():
            date.fromisoformat(source["checked"])
            if int(source["date_from_ce"]) > int(source["date_to_ce"]):
                raise ValueError(f"{source_id}: reversed date bounds")
            uuid = source["locator"].removeprefix("https://runor.raa.se/inscription?id=")
            record = source["record_uri"].removeprefix("http://kulturarvsdata.se/uu/srdb/")
            if (source["locator"] == uuid or source["record_uri"] == record
                    or str(UUID(uuid)) != uuid or str(UUID(record)) != record
                    or source["edition_id"] != "SRDB-" + record):
                raise ValueError(f"{source_id}: invalid catalogue reference")
            parent = source["derived_from"]
            if source["evidence_basis"] == "derived_text":
                if (parent not in sources or sources[parent]["derived_from"] != "none"
                        or sources[parent]["family_id"] != source["family_id"]):
                    raise ValueError(f"{source_id}: invalid textual dependency")
            elif parent != "none":
                raise ValueError(f"{source_id}: undeclared reconstruction")
            forms = [r for r in self.forms if r["source_id"] == source_id]
            if len(forms) != len(SYMBOLS) or {r["transliteration"] for r in forms} != SYMBOLS.keys():
                raise ValueError(f"{source_id}: incomplete or repeated identity")
            tokens = parse_row(source)
            for pos, form in enumerate(sorted(forms, key=lambda r: int(r["row_position"])), 1):
                self.check_slot(source, form, pos, tokens[pos - 1])

    @staticmethod
    def check_slot(source, form, pos, token):
        symbol = form["transliteration"]
        status = {"lost_record": "older_record", "derived_text": "reconstructed"}.get(
            source["evidence_basis"], "unassigned" if token == "-" else
            "damaged" if token.startswith("(") else "listed")
        # An unassigned mark retains its editorial alignment but no observed letter.
        if (form["row_position"] != str(pos) or form["token"] != token
                or (token != "-" and token.strip("()") != symbol)
                or (token == "-" and GAP_LABELS.get((source["source_id"], pos)) != symbol)
                or form["identity_id"] != "EF-" + SYMBOLS[symbol]
                or form["status"] != status or form["geometry"] != "unmeasured"
                or not form["form_id"].startswith(source["object_id"] + "-")
                or not form["form_id"].endswith(f"-{pos:02d}")):
            raise ValueError(f"{form['form_id']}: inconsistent slot {pos}")


def check_digests(directory: Path = DATA) -> None:
    expected = [hashlib.sha256((directory / name).read_bytes()).hexdigest() + "  " + name
                for name in ("sources.csv", "identities.csv")]
    if (directory / "catalogue.sha256").read_text(encoding="ascii").splitlines() != expected:
        raise ValueError("catalogue digest mismatch")


def point(pair):
    if (not isinstance(pair, (list, tuple)) or len(pair) != 2
            or any(type(x) not in (int, float) or not math.isfinite(x) for x in pair)):
        raise ValueError("expected two finite coordinates")
    return tuple(pair)


@dataclass(frozen=True)
class Segment:
    start: tuple
    end: tuple

    def __post_init__(self):
        if point(self.start) == point(self.end):
            raise ValueError("zero-length segment")

    @classmethod
    def from_record(cls, record):
        if set(record) != {"id", "ends"} or len(record["ends"]) != 2:
            raise ValueError("a straight segment requires exactly two endpoints")
        return cls(*(point(p) for p in record["ends"]))

    def contains(self, p):
        x, y = point(p)
        a, b = self.start
        c, d = self.end
        return ((x - a) * (d - b) == (y - b) * (c - a)
                and min(a, c) <= x <= max(a, c) and min(b, d) <= y <= max(b, d))


@dataclass(frozen=True)
class Crop:
    left: int
    top: int
    right: int
    bottom: int

    def validate(self, size):
        if (any(type(x) is not int for x in (self.left, self.top, self.right, self.bottom))
                or not (0 <= self.left < self.right <= size[0]
                        and 0 <= self.top < self.bottom <= size[1])):
            raise ValueError("invalid crop bounds")

    def translate(self, p, *, inverse=False):
        x, y = point(p)
        if inverse:
            x, y = x - self.left, y - self.top
        if not (0 <= x <= self.right - self.left - 1 and 0 <= y <= self.bottom - self.top - 1):
            raise ValueError("point outside crop")
        return [x, y] if inverse else [x + self.left, y + self.top]

    def transform(self, geometry, *, inverse=False):
        """Translate pixel centers only. Preserve unknown intervals and contact alternatives."""
        if set(geometry) != {"units", "segments", "gaps", "contacts"} or geometry["units"] != "px":
            raise ValueError("expected pixel geometry")
        result = deepcopy(geometry)
        segments = result["segments"]
        require_unique(segments, ("id",))
        ids = {s["id"] for s in segments}
        for item in segments:
            segment = Segment.from_record(item)
            item["ends"] = [self.translate(p, inverse=inverse) for p in (segment.start, segment.end)]
        for gap in result["gaps"]:
            if (gap["status"] != "unknown" or len(gap["ends"]) != 2
                    or not set(gap["adjacent"]) <= ids):
                raise ValueError("invalid unknown interval")
            gap["ends"] = [None if p is None else self.translate(p, inverse=inverse)
                           for p in gap["ends"]]
        for contact in result["contacts"]:
            members = set(contact["segments"])
            choices = set(contact["alternatives"])
            if (len(members) < 2 or not members <= ids or not choices
                    or not choices <= {"crossing", "junction"}):
                raise ValueError("invalid contact")
            contact["point"] = self.translate(contact["point"], inverse=inverse)
        return result

    def checked_transform(self, case):
        """Preserve the integer observations and bound roundoff on derived contacts."""
        original = case["geometry"]
        translated = self.transform(original)
        restored = self.transform(translated, inverse=True)
        error = 0
        for before, after in zip(original["contacts"], restored["contacts"], strict=True):
            # An intersection computed from two chords may be fractional even on a pixel grid.
            for u, v in zip(before["point"], after["point"], strict=True):
                if type(u) is float:
                    error = max(error, abs(u-v))
                elif u != v:
                    raise ValueError("integer contact changed")
            after["point"] = before["point"]
        limit = min(case["increment_px"] / 2, math.ulp(max(self.right, self.bottom)))
        if error > limit or restored != original:
            raise ValueError("geometry round trip failed")
        return translated, error

    def export_record(self, label, case):
        """A single reversible edit from submitted crop pixels to full-image pixels."""
        key = label + "/" + case["form_id"]
        translated, error = self.checked_transform(case)
        return {
            "input": key + "/crop", "output": key + "/image",
            "operation": "translate", "reason": "Locate observations in the registered image",
            "offset_px": [self.left, self.top], "inverse_offset_px": [-self.left, -self.top],
            "max_round_trip_error_px": error, "record": dict(case, geometry=translated),
        }


def measure_band(rows, threshold):
    """Explore a single upright. Stop a block at missing, competing or disjoint runs."""
    blocks = []
    current = []
    for y, row in enumerate(rows):
        runs = []
        for dark, columns in groupby(range(len(row)), key=lambda x: row[x] < 3 * threshold):
            if dark:
                xs = list(columns)
                if len(xs) >= 3:
                    runs.append((xs[0], xs[-1]))
        if len(runs) != 1:
            current = []
            continue
        left, right = runs[0]
        if not current or current[-1][2] < left or current[-1][1] > right:
            current = []
            blocks.append(current)
        current.append((y, left, right))

    band = max(blocks, key=len, default=[])
    if len(band) < 2:
        raise ValueError("no continuous band")
    y0, left, right = band[0]
    y1, last_left, last_right = band[-1]
    x0, x1 = (left + right) / 2, (last_left + last_right) / 2
    # Twice the horizontal residual times the row span, in integer units.
    span = y1 - y0
    maximum = outside = 0
    for y, lo, hi in band:
        error = abs((left + right - lo - hi) * span
                    + (last_left + last_right - left - right) * (y - y0))
        maximum = max(maximum, error)
        outside += error > (hi - lo + 1) * span
    return {
        "threshold": threshold, "rows": len(band), "ends": [[x0, y0], [x1, y1]],
        "max_abs_horizontal_offset_px": round(maximum / (2 * span), 6),
        "rows_outside_band": outside,
    }, band


def correction_input(record, directory=DATA):
    path = directory / "G88-A-11-rgb-sums.csv"
    source = record["input"]
    if (source["file"] != path.name
            or hashlib.sha256(path.read_bytes()).hexdigest() != source["sha256"]):
        raise ValueError("correction input digest mismatch")
    with path.open(encoding="ascii", newline="") as stream:
        rows = [[int(value) for value in row] for row in csv.reader(stream, strict=True)]
    left, top, right, bottom = record["rect_xyxy"]
    if (source["width"] != right - left or source["height"] != bottom - top
            or len(rows) != bottom - top or any(len(row) != right - left for row in rows)
            or any(not 0 <= value <= 765 for row in rows for value in row)):
        raise ValueError("invalid channel sums or crop dimensions")
    return rows


def verify_correction(rows, candidate, record):
    """Measure the band from the channel sums before comparing with the published results."""
    if (record["form_id"] != candidate["form_id"]
            or record["use"] != "development only" or record["independent_readings_used"] != 0
            or record["crop_sha256"] != candidate["crop_sha256"]
            or record["rect_xyxy"] != candidate["rect_xyxy"]
            or record["minimum_run_pixels"] != 3
            or record["accepted_for_atlas"] is not False or record["ash_state"] is not None):
        raise ValueError("incorrect correction provenance or status")
    runs = [measure_band(rows, threshold) for threshold in range(50, 101, 10)]
    if record["threshold_runs"] != [summary for summary, _ in runs]:
        raise ValueError("correction replay mismatch")
    example = record["illustration"]
    summary, band = runs[1]
    crop = Crop(*candidate["rect_xyxy"])
    if (example["threshold"] != summary["threshold"]
            or example["full_image_ends"] != [crop.translate(p) for p in summary["ends"]]
            or example["samples"] != [list(row) for row in band if row[0] % 15 == 0]):
        raise ValueError("correction illustration mismatch")
    return [result for result, _ in runs]


def replay_correction():
    registry = json.loads((DATA / "readings.json").read_text(encoding="utf-8"))
    record = json.loads((DATA / "correction.json").read_text(encoding="utf-8"))
    candidate = next(c for c in registry["candidates"] if c["form_id"] == "G88-A-11")
    return verify_correction(correction_input(record), candidate, record)


def verify_pilot(directory: Path):
    """Replay the exact data issued for the image-plane pilot, independent of JPEG decoders."""
    from PIL import Image

    registry = json.loads((DATA / "readings.json").read_text(encoding="utf-8"))
    photo = registry["candidate_image"]
    original = directory / photo["original_url"].split("/")[-1]
    if hashlib.sha256(original.read_bytes()).hexdigest() != photo["registered_image_sha256"]:
        raise ValueError("source JPEG digest mismatch")
    with Image.open(original) as image:
        if list(image.size) != photo["listed_pixels"] or image.getexif()[274] != 1:
            raise ValueError("source dimensions or orientation changed")
    count = 0
    with Image.open(directory / "raster.png") as raster:
        if (list(raster.size) != photo["listed_pixels"] or raster.mode != "RGB"
                or hashlib.sha256(raster.tobytes()).hexdigest() != photo["raster_rgb_sha256"]):
            raise ValueError("reference raster mismatch")
        for item in registry["candidates"]:
            rect = item["rect_xyxy"]
            Crop(*rect).validate(raster.size)
            path = directory / ("p" + item["form_id"][-2:] + ".png")
            if hashlib.sha256(path.read_bytes()).hexdigest() != item["crop_sha256"]:
                raise ValueError(f"crop digest mismatch for {item['form_id']}")
            with Image.open(path) as crop:
                expected = raster.crop(rect)
                if (crop.size != expected.size or crop.mode != raster.mode
                        or crop.tobytes() != expected.tobytes()):
                    raise ValueError(f"pixel mismatch for {item['form_id']}")
                if item["form_id"] == "G88-A-11":
                    record = json.loads((DATA / "correction.json").read_text(encoding="utf-8"))
                    rows = [[sum(crop.getpixel((x, y))) for x in range(crop.width)]
                            for y in range(crop.height)]
                    if rows != correction_input(record):
                        raise ValueError("published channel sums differ from the registered crop")
                    verify_correction(rows, item, record)
                count += crop.width * crop.height
    return count


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-digests", action="store_true")
    parser.add_argument("--verify-pilot", type=Path, metavar="CURATOR_DIRECTORY")
    parser.add_argument("--correction", action="store_true",
                        help="recompute and check all six Kylver thresholds from the public CSV")
    args = parser.parse_args()
    catalogue = Catalogue.load()
    catalogue.validate()
    if args.check_digests:
        check_digests()
    if args.verify_pilot is not None:
        pixels = verify_pilot(args.verify_pilot)
        if not args.correction:
            print(f"{pixels} registered crop pixels verified")
    if args.correction:
        print(json.dumps(replay_correction(), indent=2))
        return
    print(f"{len(catalogue.sources)} objects, {len({r['family_id'] for r in catalogue.sources})} "
          f"families, {len(SYMBOLS)} identities, {len(catalogue.forms)} catalogue slots")
    print(dict(Counter(r["status"] for r in catalogue.forms)))


if __name__ == "__main__":
    main()
