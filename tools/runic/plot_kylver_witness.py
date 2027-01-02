"""Illustrate the simultaneous Kylver 07 endpoint placement and both split points."""
import argparse
from math import dist

from .kylver_witness import witness
from .scale_geometry import DATA, cases
from .shape_measures import measure


def render():
    records, _ = cases()
    targets = witness(records)
    target = targets["A/G88-A-07"]
    scores = measure(target)
    if any(measure(g) != scores for g in targets.values()):
        raise ValueError("the four placements must have identical scores")

    ink, muted, teal, rust = "#153440", "#405d68", "#00746a", "#ae4415"
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="810" '
        'viewBox="0 0 1120 810" role="img" aria-labelledby="title desc">',
        '<title id="title">Four machine readings of Kylver 07 admit one common placement</title>',
        '<desc id="desc">Each endpoint can reach reader A’s corresponding position inside '
        'its uncertainty disk. B and C retain their extra points at one fifth and one third '
        'along the upper-right arm. Both scores can agree while the center remains unresolved.</desc>',
        '<rect width="1120" height="810" fill="#f0f5f5"/>',
        '<g font-family="Arial, Helvetica, sans-serif">',
    ]

    def label(x, y, content, size=17, color=ink, align="middle", weight=400):
        svg.append(f'<text x="{x}" y="{y}" text-anchor="{align}" fill="{color}" '
                   f'font-weight="{weight}" font-size="{size}">{content}</text>')

    def disk(x, y, radius):
        svg.append(f'<circle cx="{x:.3f}" cy="{y:.3f}" r="{radius:.3f}" '
                   'fill="#e5effc" stroke="#5376a0" stroke-width="1.4"/>')

    def mark(x, y, size, color):
        svg.append(f'<circle cx="{x:.3f}" cy="{y:.3f}" r="{size}" fill="{color}" '
                   'stroke="#fff" stroke-width="1.5"/>')

    label(28, 34, "ARG-01    /    KYLVER 07    /    FOUR MACHINE READINGS    /    ONE SOURCE", 15, muted, "start", 700)
    label(28, 77, "Four readings can share one geometry", 34, ink, "start", 700)
    disk(848, 68, 10)
    label(869, 74, "Endpoint uncertainty", 18, muted, "start")

    scale = 1.8
    bends = []
    for i, reader in enumerate("ABCD*"):
        cx = 128 + 216*i

        def xy(p):
            return cx + scale*(p[0]-41), 320 + scale*(p[1]-112)

        common = reader == "*"
        color = teal if common else ink
        bg = "#e0f2ee" if common else "#fff"
        svg.append(f'<rect x="{cx-100}" y="102" rx="10" width="200" height="436" fill="{bg}"/>')
        label(cx, 138, "One target" if common else "Reader " + reader, 21, color, weight=700)
        if common:
            g = target
        else:
            key = reader + "/G88-A-07"
            case = records[key]
            g = case["geometry"]
            circles = {(tuple(p), r) for s in g["segments"]
                       for p, r in zip(s["ends"], case["radii"][s["id"]], strict=True)}
            for p, r in sorted(circles):
                disk(*xy(p), scale*r)
            if reader in "BC":
                old, new = [next(s for s in v["segments"] if s["id"] == "s3")["ends"][1]
                            for v in (g, targets[key])]
                bends.append((reader, old, new, case["radii"]["s3"][1]))

        for run in g["segments"]:
            (x, y), (u, v) = map(xy, run["ends"])
            svg.append(f'<path d="M{x:.3f} {y:.3f} L{u:.3f} {v:.3f}" '
                       f'stroke="{color}" stroke-width="3.5" stroke-linecap="round"/>')
        if common:
            for _, _, new, _ in bends:
                mark(*xy(new), 5, teal)
        elif reader in "BC":
            mark(*xy(bends[-1][1]), 4, rust)
        caption = "A’s four arms" if common else f'{len(g["segments"])} segments'
        label(cx, 516, caption, 17, muted)

    label(28, 577, "Extra points on the upper-right arm", 20, ink, "start", 700)
    label(399, 577, "5× detail", 17, muted, "start")
    for x, color, text in ((724, rust, "Recorded"), (889, teal, "On the target")):
        mark(x, 571, 6, color)
        label(x+15, 577, text, 17, muted, "start")
    for i, (reader, old, new, r) in enumerate(bends):
        left = 28 + 362*i
        x, y = left+76, 673
        svg.append(f'<rect x="{left}" y="598" width="346" height="148" rx="10" fill="#fff"/>')
        ratio = 5*scale
        disk(x, y, ratio*r)
        mark(x, y, 5, rust)
        mark(x+ratio*(new[0]-old[0]), y+ratio*(new[1]-old[1]), 5, teal)
        label(left+147, 639, "Reader " + reader, 19, ink, "start", 700)
        label(left+147, 676, f"Move {dist(old, new):.2f} units", 17, muted, "start")
        label(left+147, 708, f"Radius {r} units", 17, muted, "start")

    svg.append('<rect x="752" y="598" width="340" height="148" rx="10" fill="#e0f2ee"/>')
    label(922, 639, "Attainable together", 19, teal, weight=700)
    for y, name, key in ((676, "Direction", "direction"), (708, "Hull", "hull")):
        label(780, y, name, 17, muted, "start")
        label(1064, y, scores[key], 19, ink, "end", 700)
    label(560, 785, "Both extra points can lie on the same straight arm. The center contact remains unresolved.",
          18, muted)
    return "\n".join([*svg, "</g>", "</svg>", ""])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    path = DATA / "kylver-witness.svg"
    figure = render().encode("utf-8")
    if parser.parse_args().check:
        if path.read_bytes() != figure:
            raise SystemExit("kylver-witness.svg differs from replay")
    else:
        path.write_bytes(figure)
