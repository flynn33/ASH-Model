"""Negative controls for uniqueness of direction, hull and normalized length."""
from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import combinations

from .arg01 import DATA
from .length import same_sum, terms
from .shape_measures import measure
from .source_review import export

# Schmidt, MECE336 Lecture 9, common-cathode digit table, bit 0 = a.
MASKS = (0x3F, 0x06, 0x5B, 0x4F, 0x66, 0x6D, 0x7D, 0x07, 0x7F, 0x6F)


def frame(width, height, level):
    if not 0 < level < height or width <= 0:
        raise ValueError("bar inside rectangle required")
    points = [(0, 0), (width, 0), (width, level), (width, height), (0, height), (0, level)]
    return [(points[i], points[(i+1) % 6]) for i in range(6)] + [(points[5], points[2])]


def digits():
    grid = frame(1, 2, 1)
    return {str(d): [e for i, e in enumerate(grid) if m & (1 << i)] for d, m in enumerate(MASKS)}


def score(lines):
    geometry = dict(segments=[dict(ends=e) for e in lines])
    s = measure(geometry)
    t = terms(geometry)
    # In these examples each length is an integer multiple of a unit length.
    total = sum(abs(x-u)+abs(y-v) for (x, y), (u, v) in lines)
    if any(x != u and y != v for (x, y), (u, v) in lines):
        raise ValueError("expected axis-aligned controls")
    vertices = Counter(p for e in lines for p in e)
    diameter2 = max((x-u)**2+(y-v)**2 for (x, y), (u, v) in combinations(vertices, 2))
    squared = Q(total**2, diameter2)
    if not same_sum(t, [squared]):
        raise ValueError("length replay mismatch")
    return s["direction"], s["hull"], squared


def audit():
    records, groups = [], defaultdict(list)
    for name, lines in digits().items():
        d, h, r2 = score(lines)
        groups[d, h, r2].append(name)
        degrees = Counter(p for e in lines for p in e)
        horizontal = sum(p[1] == q[1] for p, q in lines)
        records.append(dict(digit=name, mask_hex=f"{MASKS[int(name)]:02X}", bars=len(lines),
                            horizontal=horizontal, vertical=len(lines)-horizontal,
                            junctions=sum(x > 2 for x in degrees.values()), D=d, H=h, R_squared=r2,
                            eligibility="diagnostic only"))
    return records, [g for g in groups.values() if len(g) > 1]


def render():
    drawings = digits()
    chosen = [(s, drawings[s]) for s in ("2", "3", "5")] + [("1/4", frame(4, 4, 1)), ("1/2", frame(4, 4, 2))]
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1020 328" width="1020" height="328" role="img">',
           '<title>Two ways different drawings can have the same three measurements</title>',
           '<desc>Digits two, three and five have identical scores. Two squares with a crossbar at different heights also have identical scores.</desc>',
           '<rect width="1020" height="328" fill="#f0f5f5"/>',
           '<g font-family="Arial, sans-serif" font-size="19" fill="#153440" text-anchor="middle">',
           '<path d="M 520 23 V 305" stroke="#bfd2d3" stroke-width="2"/>',
           '<text x="261" y="42" font-weight="bold">Different connections</text>',
           '<text x="768" y="42" font-weight="bold">Different bar heights</text>']
    for x, (name, lines) in zip((108, 261, 414, 650, 882), chosen):
        width = max(p[0] for e in lines for p in e)
        scale = 148/max(p[1] for e in lines for p in e)
        color = "#00746a" if width == 1 else "#a33d12"
        for a, b in lines:
            u, v = [(x+scale*(p-width/2), 76+scale*q) for p, q in (a, b)]
            out.append(f'<line x1="{u[0]}" y1="{u[1]}" x2="{v[0]}" y2="{v[1]}" stroke="{color}" '
                       'stroke-width="6" stroke-linecap="round"/>')
        out.append(f'<text x="{x}" y="258">{name}</text>')
    for x, lines in [(261, chosen[0][1]), (768, chosen[-1][1])]:
        d, h, r = score(lines)
        out.append(f'<text x="{x}" y="304">D = {d}   ·   H = {h}   ·   R² = {r}</text>')
    return "\n".join(out + ['</g>', '</svg>', ''])


if __name__ == "__main__":
    rows, matches = audit()
    for name, output in (("control-pool.csv", export(rows)), ("angular-controls.svg", render())):
        if (DATA/name).read_text(encoding="utf-8") != output:
            raise SystemExit(f"{name} differs from replay")
    print("Equal score groups among the ten digits", matches)
