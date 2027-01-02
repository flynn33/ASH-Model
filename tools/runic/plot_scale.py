"""Draw corrected Kylver 17 at three sizes on a single scale."""
import argparse
import json
from fractions import Fraction
from math import sqrt

from .scale_geometry import DATA, scale


def number(value):
    """Write an SVG decimal only if it preserves the exact coordinate."""
    digits = f"{float(value):g}"
    if Fraction(digits) != value:
        raise ValueError("coordinate would be rounded in the diagram")
    return digits


def render():
    atlas = json.loads((DATA / "atlas.json").read_bytes())
    case, = [c for c in atlas["readers"]["E"]["cases"] if c["form_id"] == "G88-A-17"]
    geometry = case["geometry"]
    ink, teal, rust = "#183844", "#00776e", "#ae4819"
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="608" '
        'viewBox="0 0 1080 608" role="img" aria-labelledby="title desc">',
        '<title id="title">Tiwaz at three scales, Kylver G88-A-17, machine reader E</title>',
        '<desc id="desc">Three straight segments share one junction. The foot of each copy '
        'sits on the same baseline. Scaling changes the length of every segment by the '
        'same factor and keeps both arm-to-stem length ratios fixed.</desc>',
        '<rect width="1080" height="608" fill="#f1f5f6"/>',
        f'<g font-family="Arial, Helvetica, sans-serif" fill="{ink}">',
        '<rect x="22" y="100" width="698" height="440" rx="9" fill="white"/>',
        '<rect x="736" y="100" width="322" height="440" rx="9" fill="#e1eced"/>',
    ]

    def text(x, y, value, size=18, color=ink, anchor="start", bold=False):
        weight = "bold" if bold else "normal"
        svg.append(f'<text x="{x}" y="{y}" fill="{color}" text-anchor="{anchor}" '
                   f'font-size="{size}" font-weight="{weight}">{value}</text>')

    text(30, 36, "ARG-01   /   Kylver G88-A-17   /   Machine reader E", 17, "#45606c", bold=True)
    text(30, 78, "Tiwaz at three scales", 34, bold=True)
    text(1050, 77, "Corrected geometry   ·   One shared unit", 19, anchor="end")
    text(42, 133, "Height above foot in coordinate units", 17, "#45606c")
    baseline = 456
    for level in range(0, 301, 100):
        y = baseline - level
        color = "#859da3" if not level else "#d9e4e6"
        svg.append(f'<path d="M88 {y}H696" stroke="{color}"/>')
        text(74, y+6, level, 16, "#45606c", "end")

    # One SVG unit per scaled coordinate unit. Translate only to align the feet.
    squared_lengths = {}
    for center, factor in [(180, Fraction(1, 2)), (390, Fraction(1)), (600, Fraction(2))]:
        scaled = scale(geometry, factor)
        segments = {s["id"]: s["ends"] for s in scaled["segments"]}
        apex, foot = segments["s1"]
        y = baseline + apex[1] - foot[1]
        for key, color in zip(("s1", "s2", "s3"), (ink, teal, rust), strict=True):
            start, end = segments[key]
            if start != apex:
                raise ValueError("expected a common junction")
            dx, dy = end[0] - apex[0], end[1] - apex[1]
            original = (dx*dx + dy*dy) / (factor*factor)
            if original != squared_lengths.setdefault(key, original):
                raise ValueError("scaled length mismatch")
            svg.append(f'<path d="M{center} {number(y)}l{number(dx)} {number(dy)}" '
                       f'stroke="{color}" stroke-width="4" stroke-linecap="round"/>')
            svg.append(f'<circle cx="{number(center + dx)}" cy="{number(y + dy)}" r="4" fill="{color}"/>')
        svg.append(f'<circle cx="{center}" cy="{number(y)}" r="4.5" fill="{ink}"/>')
        text(center, 491, f"{number(factor)}×", 23, anchor="middle", bold=True)
        shift = ", ".join(f"{number(b - a)}" for a, b in zip(apex, foot, strict=True))
        text(center, 521, f"({shift})".replace("-", "−"), 19, anchor="middle")

    text(762, 145, "Length ratios", 25, bold=True)
    text(762, 174, "Same at all three sizes", 18)
    for key, label, color, y in (("s2", "Left arm", teal, 224), ("s3", "Right arm", rust, 365)):
        text(762, y, f"{label} / stem", 20, color, bold=True)
        ratio = sqrt(squared_lengths[key] / squared_lengths["s1"])
        text(762, y+44, f"{ratio:.6f}", 34, color, bold=True)
        text(762, y+76, f"√({squared_lengths[key]} / {squared_lengths['s1']})", 19)
    text(762, 504, "Decimals rounded to six places.", 16, "#45606c")
    text(30, 580, "Pairs show stem displacement (Δx, Δy) from junction to foot. "
                  "Positive x points right and positive y points down.")
    return "\n".join([*svg, "</g>", "</svg>", ""])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    target = DATA / "scale.svg"
    image = render().encode("utf-8")
    if parser.parse_args().check:
        if target.read_bytes() != image:
            raise SystemExit("scale.svg differs from the corrected geometry")
    else:
        target.write_bytes(image)
