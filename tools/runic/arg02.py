"""Lossless eight-ray instrument for marked synthetic grids only."""
from fractions import Fraction
from pathlib import Path

CONTROLS = Path(__file__).resolve().parents[2] / "docs/ash-runic-geometry/studies/controls"
VERSION = "radial-control-v1"
TIPS = ((0, 2), (1, 1), (2, 0), (1, -1), (0, -2), (-1, -1), (-2, 0), (-1, 1))
ORIGIN = (0, 0)


def point(p):
    if len(p) != 2 or any(type(x) not in (int, Fraction) for x in p):
        raise ValueError("use exact grid coordinates")
    return tuple(p)


def payload(bits):
    if not isinstance(bits, str) or len(bits) != 8 or set(bits) - set("01"):
        raise ValueError("eight binary digits required")
    return bits + str(bits.count("1") % 2)


def rays(lines, *, origin=ORIGIN, unit=1, ambiguous=False):
    if ambiguous:
        raise ValueError("ambiguous or empty drawing")
    if type(unit) not in (int, Fraction) or unit <= 0:
        raise ValueError("positive rational bar unit required")
    center = point(origin)
    result = set()
    for line in lines:
        a, b = map(point, line)
        if b == center:
            a, b = b, a
        if a != center:
            raise ValueError("every ray must meet the marked origin")
        tip = tuple(Fraction(x-y, unit) for x, y in zip(b, center))
        if tip not in TIPS or tip in result:
            raise ValueError("unknown or duplicate ray")
        result.add(TIPS[TIPS.index(tip)])
    if not result:
        raise ValueError("empty drawing")
    return result


def encode(lines, **frame):
    tips = rays(lines, **frame)
    return payload("".join("1" if tip in tips else "0" for tip in TIPS))


def draw(state):
    if not isinstance(state, str) or state != payload(state[:8]) or "1" not in state:
        raise ValueError("state has no nonempty control drawing")
    return [(ORIGIN, p) for p, b in zip(TIPS, state[:8]) if b == "1"]


def controls():
    return {f"S{8*(size-1)+i+1:02}": [(ORIGIN, TIPS[(i+j) % 8]) for j in range(size)]
            for size in (1, 2, 3) for i in range(8)}


def audit():
    drawings = controls()
    records = []
    for key, lines in drawings.items():
        state = encode(lines)
        if sorted(draw(state)) != sorted(lines):
            raise ValueError("inverse failed")
        records.append(dict(identity=key, form=key, observation=key, family="constructed",
                            state=state, reason=None))
    if len(records) != 24 or len({row["state"] for row in records}) != 24:
        raise ValueError("control coverage or collision gate failed")
    return dict(encoding=VERSION, slots=list(drawings), rows=records)
