"""Draw the three orientations of the same saved Kylver 09 reading."""
import argparse

from .invariance import LABEL, reframe
from .scale_geometry import DATA, cases
from .sensitivity import endpoints
from .shape_measures import measure


def render():
    case = cases()[0]["C/G88-A-09"]
    ink, muted = "#153440", "#405d68"
    colors = {"positive": "#00746a", "negative": "#ae4415"}
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="612" '
        'viewBox="0 0 1120 612" role="img" aria-labelledby="title desc">',
        '<title id="title">The slant verdict changes when the axes rotate</title>',
        '<desc id="desc">Kylver 09 begins with three positive slants. A frame rotation '
        'leaves two positive and one negative. Reflection exchanges their signs. '
        'The direction and hull measurements stay fixed.</desc>',
        '<rect width="1120" height="612" fill="#f0f5f5"/>',
        '<g font-family="Arial, Helvetica, sans-serif">',
    ]

    def label(x, y, content, size=17, color=ink, align="middle", weight=400):
        svg.append(f'<text x="{x}" y="{y}" text-anchor="{align}" fill="{color}" '
                   f'font-weight="{weight}" font-size="{size}">{content}</text>')

    label(28, 36, "ARG-01    /    KYLVER 09    /    MACHINE READER C", 15, muted, "start", 700)
    label(28, 80, "The same three lines can give different slant answers", 33, ink, "start", 700)
    reference = measure(case["geometry"])
    panels = [("Recorded axes", (1, 0, 1), False), ("Axes turned 53.13°", (3, 4, 5), False),
              ("Turned, then mirrored", (3, 4, 5), True)]
    for i, (title, frame, mirror) in enumerate(panels):
        g = reframe(case["geometry"], frame, mirror)
        if measure(g) != reference:
            raise ValueError("illustration changed nominal measurements")
        bounds = endpoints(dict(case, geometry=g))
        cx = 200 + 360*i
        svg.append(f'<rect x="{cx-171}" y="108" rx="10" width="342" height="384" fill="#fff"/>')
        label(cx, 143, title, 21, ink, weight=700)
        for j in range(-4, 5):
            svg.append(f'<path d="M{cx+28*j} 169v224 M{cx-140} {281+28*j}h280" '
                       'stroke="#e0e9e9" stroke-width="1" fill="none"/>')
        xs, ys = zip(*(p for s in g["segments"] for p in s["ends"]))
        mid_x, mid_y = (max(xs)+min(xs))/2, (max(ys)+min(ys))/2
        signs = []
        for s in g["segments"]:
            slant = bounds["segments"][s["id"]]["slant"]
            color = colors[slant]
            signs.append("+" if slant == "positive" else "−")
            a, b = [(cx + 1.4*(x-mid_x), 281 + 1.4*(y-mid_y)) for x, y in s["ends"]]
            svg.append(f'<path d="M{a[0]:.3f} {a[1]:.3f}L{b[0]:.3f} {b[1]:.3f}" '
                       f'stroke="{color}" stroke-width="5" stroke-linecap="round"/>')
        label(cx, 431, "Slants     " + "   ".join(signs), 18, muted)
        label(cx, 467, "Both directions?   " + LABEL[bounds["both_slants"]].capitalize(), 21, ink, weight=700)
    for x, title, key in [(245, "Direction score", "direction"), (730, "Hull score", "hull")]:
        label(x, 544, title, 19, muted, "start")
        label(x+170, 544, str(reference[key]), 23, ink, "start", 700)
    label(560, 585, "Both scores stay fixed. Each grid step is 20 units. The two contact decisions remain open.", 18, muted)
    return "\n".join([*svg, "</g>", "</svg>", ""])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    path = DATA / "invariance.svg"
    figure = render().encode("utf-8")
    if parser.parse_args().check:
        if path.read_bytes() != figure:
            raise SystemExit("invariance.svg differs from replay")
    else:
        path.write_bytes(figure)
