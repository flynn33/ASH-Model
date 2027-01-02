"""Replay a post hoc comparison of printed position 07. Only --images needs Pillow."""
import argparse
import hashlib
import json
import runpy
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
HISTORY = runpy.run_path(str(HERE / "verify_history.py"))
DIGEST, SIZE, _, THRESHOLDS, CENTERS = HISTORY["SOURCES"]["drawing"]
# Upper left, lower right, upper right, lower left. Interior samples only.
PLATES = {
    "Kylver": (DIGEST, SIZE, CENTERS[2:6]),
    "Grumpan": ("158064b99576fed47e47ee0d175a9377652a7ff8533874bbd9af9aa56074c79d",
                (863, 70), [(224, 18), (239, 54), (241, 18), (221, 54)]),
}
NOMINAL = (128, 0, 0)


def sample(name, path):
    digest, size, centers = PLATES[name]
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"{name} JPEG mismatch")
    from PIL import Image
    with Image.open(path) as image:
        if image.size != size or image.mode != "L":
            raise ValueError("wrong image frame")
        pixels = image.load()
        return [[[pixels[x, y] for x in range(u - 4, u + 5)]
                 for y in range(v - 1, v + 2)] for u, v in centers]


def angles(name, rows):
    if len(rows) != 4 or any(len(block) != 3 or any(
        len(row) != 9 or any(type(n) is not int or not 0 <= n <= 255 for n in row)
        for row in block) for block in rows):
        raise ValueError("invalid cross sections")
    output = {}
    for t, top, bottom in product(THRESHOLDS, (-1, 0, 1), (-1, 0, 1)):
        ends = [HISTORY["midpoint"](block[1 + shift], u, v + shift, t)
                for (u, v), block, shift in zip(
                    PLATES[name][2], rows, [top, bottom] * 2, strict=True)]
        if None in ends:
            continue
        delta = abs(HISTORY["angle"](ends[:2]) - HISTORY["angle"](ends[2:]))
        output[t, top, bottom] = min(delta, 180 - delta)
    return output


def summarize(values):
    return {
        "nominal_deg": round(values[NOMINAL], 6) if NOMINAL in values else None,
        "range_deg": [round(f(values.values()), 6) for f in (min, max)] if values else None,
        "usable_of_27": len(values),
    }


def compare(kylver, grumpan):
    paired = {key: grumpan[key] - kylver[key] for key in kylver.keys() & grumpan.keys()}
    return {"Kylver": summarize(kylver), "Grumpan": summarize(grumpan),
            "Grumpan_minus_Kylver": summarize(paired)}


def read(name, expected):
    data = (HERE / name).read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"{name} digest mismatch")
    return json.loads(data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--images", nargs=2, type=Path, metavar=("KYLVER", "GRUMPAN"))
    args = parser.parse_args()
    k = read("history.json", "18ad36d1c405f536064e50c5949051ee36a0e3efb4c5194267babaa4ae3d47c6")
    g = read("plate-samples.json", "be09a3a7c072877ba478024b394aa96d424cae17937b2f2d395e2832f9eb1647")
    rows = {"Kylver": k["drawing"]["samples"][2:6], "Grumpan": g["samples"]}
    if args.images:
        for name, path in zip(rows, args.images, strict=True):
            if sample(name, path) != rows[name]:
                raise ValueError(f"{name} pixel mismatch")
    result = compare(angles("Kylver", rows["Kylver"]), angles("Grumpan", rows["Grumpan"]))
    if result != g["results"]:
        raise ValueError("plate comparison mismatch")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
