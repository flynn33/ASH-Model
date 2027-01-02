"""Plot the three Kylver 17 junction positions on a common scale."""
import argparse
from math import acos, degrees, sqrt

from .scale_geometry import DATA, cases
from .tiwaz_sensitivity import analyze


def render():
    records, _ = cases()
    cases_17 = [records[r + "/G88-A-17"] for r in "EF"]
    data = analyze(cases_17[0])
    tips, scenarios = data["fixed_tips"], data["scenarios"]
    apex = scenarios["recorded"]["apex"]
    for case in cases_17:
        if analyze(case)["scenarios"] != scenarios or any(
                case["radii"][s["id"]][s["ends"].index(apex)] != 4
                for s in case["geometry"]["segments"]):
            raise ValueError("the figure requires matching positions and four-unit apex limits")
    ink, muted, left, right = "#153440", "#47616a", "#007369", "#aa4515"
    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1110" height="625" '
        'viewBox="0 0 1110 625" role="img" aria-labelledby="title desc">',
        '<title id="title">Kylver 17 at three permitted junction positions</title>',
        '<desc id="desc">Moving the common junction left makes the right arm longer. '
        'Moving it down makes the opening obtuse. All three tips remain fixed.</desc>',
        '<rect width="1110" height="625" fill="#f0f5f5"/>',
        '<g font-family="Arial, Helvetica, sans-serif">',
    ]

    def text(x, y, label, size=18, color=ink, align="middle", weight=400):
        svg.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
                   f'text-anchor="{align}" font-weight="{weight}">{label}</text>')

    text(30, 35, "ARG-01    /    KYLVER 17    /    MACHINE READERS E AND F", 15, muted, "start", 700)
    text(30, 81, "How far can the junction move?", 35, ink, "start", 700)
    text(1080, 79, "Fixed tips    ·    One scale    ·    Radius 4", 18, muted, "end")
    for i, (key, label) in enumerate((("recorded", "Recorded"), ("left_shift", "Four units left"),
                                      ("down_shift", "Four units down"))):
        center = 199 + 356*i
        row = scenarios[key]
        p = row["apex"]

        def xy(point):
            return center + 6*(point[0] - apex[0]), 219 + 6*(point[1] - apex[1])

        svg.append(f'<rect x="{center-169}" y="106" width="338" height="450" rx="12" fill="#fff"/>')
        text(center, 142, label, 22, ink, weight=700)
        text(center, 168, f"({p[0]}, {p[1]})", 17, muted)
        svg.append(f'<circle cx="{center}" cy="219" r="24" fill="#e7effa" stroke="#5376a0"/>')
        x, y = xy(p)
        for sid, color in (("s1", ink), ("s2", left), ("s3", right)):
            u, v = xy(tips[sid])
            if sid == "s1":
                # Clip the stem on the line to the fixed foot, in the same window for all views.
                u, v = x + (u-x)*(414-y)/(v-y), 414
            else:
                svg.append(f'<circle cx="{u}" cy="{v}" r="5" fill="{color}"/>')
            svg.append(f'<path d="M{x} {y} L{u:.6f} {v}" stroke="{color}" stroke-width="4"/>')
        svg.append(f'<circle cx="{x}" cy="{y}" r="5.5" fill="{ink}"/>')
        svg.append(f'<path d="M{center-143} 431 h286" stroke="#d2dfe1"/>')
        a, b = row["left_squared"], row["right_squared"]
        angle = degrees(acos(row["arm_dot"]/sqrt(a*b)))
        text(center, 465, "Left arm longer" if a > b else "Right arm longer", 21,
             left if a > b else right, weight=700)
        text(center, 492, f"Squared lengths    {a}  |  {b}", 17, muted)
        text(center, 533, f"{angle:.2f}°    {'Acute' if row['arm_dot'] > 0 else 'Obtuse'}", 21, ink, weight=700)
    text(555, 592, "The disk bounds the shared junction. Each view shows the same upper section of the stem.", 18, muted)
    return "\n".join([*svg, "</g>", "</svg>", ""])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    path = DATA / "sensitivity.svg"
    figure = render().encode("utf-8")
    if parser.parse_args().check:
        if path.read_bytes() != figure:
            raise SystemExit("sensitivity.svg differs from the shared-junction replay")
    else:
        path.write_bytes(figure)
