"""Cross-check the Kylver band calculation with exact fractions and no project imports."""

import csv
import hashlib
import json
import re
from fractions import Fraction
from pathlib import Path


def calculate(rows, threshold):
    blocks = []
    previous_y = -2
    for y, values in enumerate(rows):
        mask = "".join("1" if Fraction(value, 3) < threshold else "0" for value in values)
        matches = list(re.finditer("1{3,}", mask))
        if len(matches) != 1:
            continue
        columns = set(range(*matches[0].span()))
        if y != previous_y + 1 or columns.isdisjoint(blocks[-1][-1][1]):
            blocks.append([])
        blocks[-1].append((y, columns))
        previous_y = y

    band = max(blocks, key=len, default=[])
    if len(band) < 2:
        raise ValueError("no measurable interval")

    def center(columns):
        return Fraction(sum(columns), len(columns))

    first, last = band[0][0], band[-1][0]
    a, b = center(band[0][1]), center(band[-1][1])
    errors = []
    outside = 0
    for y, columns in band:
        x = ((last - y) * a + (y - first) * b) / (last - first)
        errors.append(abs(x - center(columns)))
        if min(abs(x - col) for col in columns) > Fraction(1, 2):
            outside += 1
    maximum = max(errors)
    return {
        "threshold": threshold,
        "rows": len(band),
        "ends": [[a, first], [b, last]],
        "max_abs_horizontal_offset_px": round(maximum, 6),
        "rows_outside_band": outside,
    }, maximum


def main():
    directory = Path(__file__).resolve().parent
    source = directory / "G88-A-11-rgb-sums.csv"
    with source.open(encoding="ascii", newline="") as stream:
        rows = [list(map(int, row)) for row in csv.reader(stream)]
    if len(rows) != 224 or any(len(row) != 43 for row in rows):
        raise ValueError("expected 224 rows of 43 values")
    results = [calculate(rows, t) for t in range(50, 101, 10)]

    # Load expected results only after computing from the numeric input.
    expected = json.loads((directory / "correction.json").read_text(encoding="utf-8"),
                          parse_float=Fraction)
    if hashlib.sha256(source.read_bytes()).hexdigest() != expected["input"]["sha256"]:
        raise ValueError("channel sum digest mismatch")
    for (actual, maximum), reference in zip(results, expected["threshold_runs"], strict=True):
        if actual != reference:
            raise ValueError(f"result mismatch at threshold {actual['threshold']}")
        print(f"threshold {actual['threshold']:3d}  rows {actual['rows']:2d}  "
              f"maximum horizontal offset {maximum} px")
    print("PASS: six threshold results agree")


if __name__ == "__main__":
    main()
