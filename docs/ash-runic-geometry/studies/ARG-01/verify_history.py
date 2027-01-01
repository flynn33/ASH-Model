"""Replay Kylver cross sections. Only --images requires Pillow."""
import argparse
import csv
import hashlib
import json
import math
from fractions import Fraction
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
# Top and bottom window centers, in pairs. The diagonal pairs are hypotheses.
SOURCES = {
    "drawing": ("b222b49419ef497ce2cefd6b4799ebf139dce7966617f1e7c17414c39bb5b30b",
                (857, 140), "L", (64, 128, 192),
                [(10, 40), (20, 89), (159, 38), (172, 87),
                 (173, 38), (158, 87), (270, 40), (274, 89)]),
    "museum": ("f41e0fa99d6aa1d3882e434dd511e48a47bbe8cee2778d24abe015500474549c",
               (768, 510), "RGB", (190, 235, 280),
               [(99, 140), (98, 172), (214, 166), (214, 196),
                (226, 166), (205, 196), (298, 196), (294, 216)]),
}
NAMES = ("01", "07_left_top", "07_right_top", "11")


def sample(source, path):
    from PIL import Image
    digest, size, mode, _, centers = SOURCES[source]
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"{source} JPEG mismatch")
    with Image.open(path) as image:
        if image.size != size or image.mode != mode:
            raise ValueError("wrong image frame")
        pixels = image.load()
        return [[[pixels[x, y] if mode == "L" else sum(pixels[x, y])
                  for x in range(u - 4, u + 5)] for y in range(v - 1, v + 2)]
                for u, v in centers]


def midpoint(row, u, y, threshold):
    dark = [i for i, value in enumerate(row) if value <= threshold]
    if not dark or dark[0] == 0 or dark[-1] == 8 or dark[-1] - dark[0] + 1 != len(dark):
        return None
    return [u - 4 + (dark[0] + dark[-1]) / 2, y]


def angle(chord):
    (x, y), (u, v) = chord
    return math.degrees(math.atan2(u - x, v - y))


def measure(source, rows):
    _, _, mode, thresholds, centers = SOURCES[source]
    limit = 255 if mode == "L" else 765
    if len(rows) != 8 or any(len(block) != 3 or any(
        len(row) != 9 or any(type(n) is not int or not 0 <= n <= limit for n in row)
        for row in block) for block in rows):
        raise ValueError("invalid cross sections")
    angles = {key: [] for key in (*NAMES, "07_acute", "01_minus_11")}
    nominal = {}
    for t, top, bottom in product(thresholds, (-1, 0, 1), (-1, 0, 1)):
        picks = [midpoint(block[shift + 1], u, v + shift, t)
                 for (u, v), block, shift in zip(centers, rows, [top, bottom] * 4, strict=True)]
        chords = dict(zip(NAMES, zip(picks[::2], picks[1::2]), strict=True))
        values = {key: angle(pair) for key, pair in chords.items() if None not in pair}
        if "07_left_top" in values and "07_right_top" in values:
            delta = abs(values["07_left_top"] - values["07_right_top"])
            values["07_acute"] = min(delta, 180 - delta)
        if "01" in values and "11" in values:
            values["01_minus_11"] = values["01"] - values["11"]
        for key, value in values.items():
            angles[key].append(value)
        if (t, top, bottom) == (thresholds[1], 0, 0):
            nominal = {"ends_px": {k: list(v) for k, v in chords.items()},
                       "degrees": {k: round(v, 6) for k, v in values.items()}}
    return {"nominal": nominal, "sensitivity": {
        k: {"usable_of_27": len(a), "degrees": [round(min(a), 6), round(max(a), 6)] if a else None}
        for k, a in angles.items()}}


def normalized(points):
    """Exact translation and positive isotropic scale removal in the original axes."""
    xs, ys = zip(*points)
    span = max(max(xs) - min(xs), max(ys) - min(ys))
    if not span:
        raise ValueError("zero span")
    return tuple(((Fraction(x) - min(xs)) / span, (Fraction(y) - min(ys)) / span)
                 for x, y in points)


def check_scale(points):
    pts = [(Fraction(str(x)), Fraction(str(y))) for x, y in points]
    reference = normalized(pts)
    for scale in (Fraction(1, 1000), Fraction(1, 2), Fraction(7, 3), Fraction(1000)):
        if normalized([(x * scale + 13, y * scale - 5) for x, y in pts]) != reference:
            raise ValueError("scale check failed")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--images", nargs=2, type=Path, metavar=("DRAWING", "MUSEUM"))
    args = parser.parse_args()
    table = HERE / "runesdb.csv"
    if hashlib.sha256(table.read_bytes()).hexdigest() != (
        "d413d80525ab24c50b3f896d7b7725bfa03ceba700d615bc43a8fdddac72e8f8"
    ):
        raise ValueError("RuneS table changed")
    with table.open(encoding="utf-8") as f, (HERE / "identities.csv").open(encoding="utf-8") as g:
        fields = ("form_id", "transliteration")
        runor = [r for r in csv.DictReader(g) if r["source_id"] == "RUNOR-G88"]
        for a, b in zip(csv.DictReader(f), runor, strict=True):
            if any(a[k] != b[k] for k in fields):
                raise ValueError("catalogue alignment mismatch")
    records = json.loads((HERE / "history.json").read_text(encoding="utf-8"))
    if hashlib.sha256((HERE / "history.json").read_bytes()).hexdigest() != (
        "18ad36d1c405f536064e50c5949051ee36a0e3efb4c5194267babaa4ae3d47c6"
    ):
        raise ValueError("historical record digest mismatch")
    for i, source in enumerate(SOURCES):
        record = records[source]
        rows = record["samples"]
        if args.images and sample(source, args.images[i]) != rows:
            raise ValueError(f"{source} pixel mismatch")
        result = measure(source, rows)
        if result != record["results"]:
            raise ValueError(f"{source} measurement mismatch")
        ends = result["nominal"]["ends_px"]
        for group in (["01"], ["07_left_top", "07_right_top"], ["11"]):
            check_scale([p for key in group for p in ends[key]])
        print(source, result["nominal"]["degrees"], "scale checks passed")


if __name__ == "__main__":
    main()
