"""Candidate feasibility for one missing ray on the marked synthetic grid."""
import argparse
import csv
from io import StringIO
from pathlib import Path

from .arg02 import draw, encode, payload, TIPS, ORIGIN
from .arg03 import MESSAGES

OUTPUT = Path(__file__).resolve().parents[2]/"docs/ash-runic-geometry/studies/ARG-19/orbit-check.csv"


def representative(state):
    if not isinstance(state, str) or state != payload(state[:8]):
        raise ValueError("even nine-bit state required")
    return format(min(int(state, 2) ^ c for c in MESSAGES), "09b")


def candidates(visible):
    """Enumerate all single absent rays, retaining the orbit required by each."""
    drawing = draw(visible)
    options = {}
    for i, bit in enumerate(visible[:8]):
        if bit == "0":
            proposed = encode([*drawing, (ORIGIN, TIPS[i])])
            orbit = representative(proposed)
            if orbit == representative(visible) or orbit in options:
                raise ValueError("one-ray correction violates the distance bound")
            options[orbit] = i+1
    return options


def table():
    orbits = sorted({representative(payload(f"{n:08b}")) for n in range(256)})
    out = StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["visible", "visible_orbit", "absent", *("orbit_"+x for x in orbits)])
    for n in range(1, 255):
        visible = payload(f"{n:08b}")
        options = candidates(visible)
        writer.writerow([visible, representative(visible), len(options),
                         *(options.get(x, "-") for x in orbits)])
    return out.getvalue().encode()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    output = table()
    if args.check:
        if OUTPUT.read_bytes() != output:
            raise SystemExit("one-ray orbit table differs")
        print("Verified constructed one-ray candidate sets")
    else:
        print(output.decode(), end="")
