"""Render the position 07 illustration comparison from the two measurement records."""
import argparse
import json

from .arg01 import DATA
from .compare_inscriptions import illustrations


def render():
    sources = (("Kylver", "#006e72"), ("Grumpan", "#a44413"))
    tips = illustrations()["07_deg"]
    scans = json.loads((DATA / "plate-samples.json").read_bytes())["results"]
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="498" '
        'viewBox="0 0 1120 498" role="img" aria-labelledby="title desc">',
        '<title id="title">Position 07 · Acute angles in two printed drawings</title>',
        '<desc id="desc">Two machine readers used outer tips. Scanlines used interior bands. '
        'All three measurements give a larger angle in the Grumpan drawing. '
        'Each row lists the nominal angle and its conditional range in degrees.</desc>',
        '<rect width="1120" height="498" fill="#f1f5f6"/>',
        '<g font-family="Arial, Helvetica, sans-serif" font-size="18" fill="#183844">',
    ]

    def text(x, y, value, style=""):
        svg.append(f'<text x="{x}" y="{y}"{style}>{value}</text>')

    def position(angle):
        return 244 + (angle - 30) * 15

    bold = ' font-weight="bold"'
    end = ' text-anchor="end"'
    text(28, 35, "ARG-01   /   POSITION 07", bold + ' fill="#45606c"')
    text(28, 74, "Acute angles in the printed drawings", bold + ' font-size="32"')
    text(1092, 73, "1934 illustrations  ·  degrees", end + ' fill="#45606c"')
    for y in (126, 218, 310):
        svg.append(f'<rect x="16" y="{y}" width="1088" height="86" rx="6" fill="white"/>')
    for tick in range(30, 66, 5):
        x = position(tick)
        text(x, 113, f"{tick}°", ' text-anchor="middle" fill="#45606c"')
        svg.append(f'<path d="M{x} 126V396" stroke="#c8d7db"/>')
    text(28, 113, "Method", bold)
    text(132, 113, "Drawing", bold)
    text(898, 113, "Nominal", bold + end)
    text(1090, 113, "Range", bold + end)
    for i, method in enumerate(("I", "J", "Scanlines")):
        text(28, 175 + 92*i, f"Reader {method}" if i < 2 else method, bold)
        for j, (name, color) in enumerate(sources):
            if i < 2:
                angle, low, high = tips[j][method]
            else:
                angle, (low, high) = scans[name]["nominal_deg"], scans[name]["range_deg"]
            if not 30 <= low <= angle <= high <= 65:
                raise ValueError("angle or interval outside the plotted scale")
            y = 151 + 92*i + 36*j
            text(132, y+6, name, f' fill="{color}"')
            a, b, c = (position(n) for n in (low, high, angle))
            svg.append(f'<path d="M{a:.3f} {y}H{b:.3f}M{a:.3f} {y-7}v14M{b:.3f} {y-7}v14" '
                       f'stroke="{color}" stroke-width="2.5"/>')
            svg.append(f'<circle cx="{c:.3f}" cy="{y}" r="5" fill="{color}"/>')
            text(898, y+6, f"{angle:.2f}°", bold + end)
            text(1090, y+6, f"{low:.2f}° – {high:.2f}°", end)
    text(28, 431, "Reader ranges use the reported endpoint radii. Scanline ranges span 27 settings of row position and ink threshold.")
    text(28, 464, "The ranges describe measurements of the illustrations only. They do not estimate angles on the objects.", bold)
    return "\n".join([*svg, "</g>", "</svg>", ""])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    output = DATA / "comparison.svg"
    image = render().encode("utf-8")
    if parser.parse_args().check:
        if output.read_bytes() != image:
            raise SystemExit("comparison.svg does not match the measurements")
    else:
        output.write_bytes(image)
