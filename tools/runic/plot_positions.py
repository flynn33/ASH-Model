"""Render the three exact constructions at equal diameter for visual comparison."""
import argparse
from itertools import combinations, pairwise
from math import dist, sqrt

from .positions import audit
from .scale_geometry import DATA


def drawings(witnesses):
    """Round quadratic roots only here, after the exact comparisons."""
    first, second, third = [witnesses[k] for k in ("06-24", "07-09", "10-17")]
    p, q = first["tips"]
    t, h = (1-sqrt(first["radicand"]))/2, first["hull"]
    x, y = q[0]-p[0], q[1]-p[1]
    m = p[0]+t*x-h*y, p[1]+t*y+h*x
    yield first, [(p, m), (m, q)], [*pairwise(first["chain"]), first["diagonal"]]
    yield second, second["left_lines"], second["right_lines"]
    p, q = third["stem"]
    a, h = sqrt(third["radicand"])-1, third["hull"]
    x, y = q[0]-p[0], q[1]-p[1]
    v = (a*x+h*y, a*y-h*x)
    u, z = [tuple(c+s*d/2 for c, d in zip(third["center"], v)) for s in (-1, 1)]
    tip, *arms = third["fork"]
    yield third, [(p, q), (u, z)], [(tip, end) for end in arms]


def render(report):
    ink, muted, teal, rust = "#153440", "#405d68", "#00746a", "#ae4415"
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1140" height="542" '
        'viewBox="0 0 1140 542" role="img" aria-labelledby="title desc">',
        '<title id="title">Three pairs of Kylver positions with identical scores</title>',
        '<desc id="desc">At each pair of positions, permitted movements give the same '
        'direction spread and hull ratio. Corrected lines at 06 and 24, 07 and 09, '
        'and 10 and 17 are scaled uniformly to equal diameter.</desc>',
        '<rect width="1140" height="542" fill="#edf4f4"/>',
        '<g font-family="Arial, Helvetica, sans-serif">',
    ]

    def label(x, y, content, size=17, color=ink, weight=400, anchor="middle"):
        svg.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" fill="{color}" '
                   f'font-weight="{weight}" font-size="{size}">{content}</text>')

    label(27, 34, "ARG-01   /   KYLVER   /   CORRECTED GEOMETRY", 15, muted, 700, "start")
    label(27, 77, "Different positions can give exactly the same two scores", 32, ink, 700, "start")
    for i, (w, left, right) in enumerate(drawings(report["witnesses"])):
        cx = 204 + i*366
        svg.append(f'<rect x="{cx-174}" y="100" width="348" height="386" rx="12" fill="#fff"/>')
        for label_key, x, color, runs in (("left", cx-81, teal, left), ("right", cx+81, rust, right)):
            key = w[label_key]
            label(x, 137, f'{key[-2:]}  ·  Reader {key[0]}', 19, color, 700)
            points = [p for pair in runs for p in pair]
            size = 204 / max(dist(p, q) for p, q in combinations(points, 2))
            ox, oy = [(max(axis)+min(axis))/2 for axis in zip(*points)]
            for p, q in runs:
                (u, v), (r, s) = [(x+(a-ox)*size, 267+(b-oy)*size) for a, b in (p, q)]
                svg.append(f'<line x1="{u:.3f}" y1="{v:.3f}" x2="{r:.3f}" y2="{s:.3f}" '
                           f'stroke="{color}" stroke-width="4.5" stroke-linecap="round"/>')
        svg.append(f'<path d="M {cx-149} 393 h 298" stroke="#d7e3e3"/>')
        for y, name, score in ((427, "Direction", "direction"), (461, "Hull", "hull")):
            label(cx-149, y, name, 18, muted, anchor="start")
            label(cx+149, y, str(w[score]), 19, ink, 700, "end")
    label(30, 520, "Each drawing has the same diameter. The lines show possible placements within the endpoint limits.",
          19, muted, anchor="start")
    return "\n".join(svg + ["</g>", "</svg>", ""])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    svg = render(audit())
    if args.check:
        if (DATA / "positions.svg").read_text(encoding="utf-8") != svg:
            raise SystemExit("positions.svg differs from replay")
        print("Verified all three Kylver position drawings")
    else:
        print(svg, end="")


if __name__ == "__main__":
    main()
