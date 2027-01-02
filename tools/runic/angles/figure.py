"""Draw one feasible set of corrected lines from rational coordinates."""
from fractions import Fraction as Q
from math import atan2, cos, sin

from .feasibility import common, straight_x
from .sectors import display


def render(records):
    x = straight_x(records, Q(8, 25), Q(5, 14))
    others = common(records, Q(3, 2))
    rows = ['<svg xmlns="http://www.w3.org/2000/svg" width="960" height="364" viewBox="0 0 960 364" role="img">',
            '<title>Possible corrected Kylver geometry at four positions</title>',
            '<desc>Position 07 admits an X with a 37.40 degree opening. Two contacts at 09 and '
            'one each at 10 and 24 simultaneously admit a 56.31 degree opening.</desc>',
            '<rect width="960" height="364" fill="#f7f6ef"/>',
            '<g fill="#173f42" text-anchor="middle" font-family="Arial, sans-serif">',
            '<text x="120" y="31" font-size="18">Straight X</text>',
            '<text x="600" y="31" font-size="18">One shared opening at four contacts</text>',
            '<path d="M240 12V346 M30 50H210 M270 50H930" fill="none" stroke="#b7c7bf"/>']
    for i, key in enumerate(("A/G88-A-07", "D/G88-A-09", "D/G88-A-10", "E/G88-A-24")):
        sample = others if i else x
        item = sample["placements"][key]
        lines = item["ends"]
        xs, ys = zip(*(p for e in lines.values() for p in e))
        cx = 120 + 240*i
        color = "#007267" if i else "#af460e"
        mid = (min(xs)+max(xs))/2, (min(ys)+max(ys))/2

        def project(p):
            return cx+1.16*(p[0]-mid[0]), 173+1.16*(p[1]-mid[1])

        for c in item["contacts"][-(2 if i == 1 else 1):]:
            u, v = project(c["point"])
            start = None
            for ray, (d, s) in zip(c["rays"], c["sectors"], strict=True):
                if d > 0 and s > 0:
                    name, endpoint = ray.split(".")
                    a, b = project(lines[name][int(endpoint)])
                    direction = atan2(b-v, a-u)
                    if start is None or sin(direction) < sin(start):
                        start = direction
            if start is None:
                raise ValueError("missing acute sector")
            end = start+atan2(sample['tangent'], 1)
            a, b = u+28*cos(start), v+28*sin(start)
            h, k = u+28*cos(end), v+28*sin(end)
            rows.append(f'<path d="M{u:.2f} {v:.2f}L{a:.2f} {b:.2f}A28 28 0 0 1 {h:.2f} {k:.2f}Z" '
                        f'fill="{color}" fill-opacity=".20" stroke="{color}" stroke-width="2"/>')
        for p, q in lines.values():
            a, b = project(p)
            h, k = project(q)
            rows.append(f'<path d="M{a:.2f} {b:.2f}L{h:.2f} {k:.2f}" stroke="#193d40" '
                        'stroke-width="4" stroke-linecap="round"/>')
        rows.append(f'<text x="{cx}" y="306" font-size="21" fill="{color}" font-weight="bold">'
                    f'{display((1, sample["tangent"])):.2f}°</text>')
        rows.append(f'<text x="{cx}" y="338" font-size="17">Kylver {key[-2:]}</text>')
    return ('\n'.join(rows+['</g>', '</svg>', ''])).encode()
