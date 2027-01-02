"""Render the registered two-bar and open-path controls with one scale throughout."""
import argparse

from .arg15 import BASE, controls


def render():
    samples = controls()
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 444" width="1080" height="444" '
        'role="img" aria-labelledby="title desc">',
        '<title id="title">Junction order and its limits</title>',
        '<desc id="desc">Two pairs of examples at a common scale. The square crossbars differ in '
        'spacing. Moving a vertical step leaves every tested description unchanged.</desc>',
        '<rect width="1080" height="444" fill="#f5f5ef"/>',
        '<g font-family="Arial, sans-serif" fill="#18373e">',
    ]

    def label(x, y, words, size=18, weight=400, color="#18373e"):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                   f'fill="{color}">{words}</text>')

    label(26, 35, "ARG-15   /   CORRECTED STRAIGHT SEGMENTS   /   CONSTRUCTED CONTROLS", 15, 700)
    for index, (family, heading, scores, examples, note) in enumerate((
        ("squares", "Order separates these squares", "D = 4/9      H = 1      R² = 18",
         [("bars-23", "Spacing 1/8"), ("bars-25", "Spacing 3/8")],
         "Both have nearest-end fractions of 1/4 and 3/8."),
        ("steps", "Moving the bends leaves a tie", "D = 4/9      H = 2/5      R² = 9/5",
         [("step-1", "Bend at 1/4"), ("step-2", "Bend at 1/2")],
         "Neither path has an internal branch."),
    )):
        x = 22 + index*526
        svg.append(f'<rect x="{x}" y="57" width="510" height="367" rx="14" fill="#ffffff"/>')
        label(x+22, 99, heading, 24, 700)
        label(x+22, 131, scores.replace("      ", "　　"), 18, 400, "#476065")
        for i, (key, legend) in enumerate(examples):
            form = samples[family][key]
            start = x+57+i*239
            top = 157+index*38
            color = ("#006d66", "#ac451a")[i]
            for run in form.runs:
                points = " ".join(f"{int(start+38*u)},{int(top+38*v)}" for u, v in run.points)
                svg.append(f'<polyline points="{points}" stroke="{color}" stroke-width="5" '
                           'stroke-linecap="round" fill="none"/>')
            for u, v in form.degree:
                svg.append(f'<circle cx="{int(start+38*u)}" cy="{int(top+38*v)}" r="5" '
                           f'fill="{color}" stroke="white" stroke-width="1.5"/>')
            label(start+19, 349, legend, 19, 700, color)
        svg.append(f'<path d="M{x+22} 370 h466" stroke="#d4deda"/>')
        label(x+22, 401, note, 17)
    return "\n".join(svg+["</g>", "</svg>", ""])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    if parser.parse_args().check:
        if (BASE/"contacts.svg").read_bytes() != render().encode():
            raise SystemExit("contacts.svg differs from exact controls")
        print("Verified junction illustration")
    else:
        print(render(), end="")
