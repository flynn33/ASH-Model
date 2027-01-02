"""Check simultaneous incidence witnesses without modifying the archived readings."""
from copy import deepcopy
from fractions import Fraction as Q
from itertools import combinations, product

from . import positions
from .junction_order import Run, distance2, fraction, point, reduce_runs


def placements(records):
    placed = positions.repeat_placements(records)
    groups, _ = positions.select(records)
    for pos, keys in groups.items():
        for key in keys:
            g = deepcopy(placed.get(key, records[key]["geometry"]))
            placed[key] = g
            segments = {s["id"]: s["ends"] for s in g["segments"]}
            if pos == "09":
                # Use D's staves, at the heights of D's two crossbar tips.
                for i, stave in enumerate(("s1", "s2")):
                    (x, y), (u, v) = segments[stave]
                    h = segments["s3"][i][1]
                    tip = [x + Q((u-x)*(h-y), v-y), h]
                    segments["s3"][i] = tip
                    g["contacts"][i]["point"] = tip
            elif pos == "10":
                for p in segments["s1"]:
                    p[0] += Q(2, 49)
                for p in segments["s2"]:
                    p[1] += Q(11, 53)
            elif pos == "24":
                for p in segments["s6"]:
                    p[0] -= Q(1, 5)
    return placed


def _intersects(a, b, c, d):
    def side(p, q, r):
        return (q[0]-p[0])*(r[1]-p[1]) - (q[1]-p[1])*(r[0]-p[0])

    for i in (0, 1):
        if (max(a[i], b[i]) < min(c[i], d[i]) or max(c[i], d[i]) < min(a[i], b[i])):
            return False
    return (side(a, b, c)*side(a, b, d) <= 0 and side(c, d, a)*side(c, d, b) <= 0)


def validate(case, g):
    """Check every incident endpoint disk and every declared point on its runs."""
    raw = case["geometry"]
    if g["gaps"] or raw["gaps"] or raw["units"] != g["units"]:
        raise ValueError("need complete geometry in original units")
    lines, moves = {}, {}
    for old, new in zip(raw["segments"], g["segments"], strict=True):
        name = old["id"]
        if name != new["id"] or name in lines:
            raise ValueError("segment identity changed")
        a, b = lines[name] = tuple(map(point, new["ends"]))
        if a == b:
            raise ValueError("collapsed segment")
        for p, q, r in zip(old["ends"], (a, b), case["radii"][name], strict=True):
            p = point(p)
            if r < 0 or distance2(p, q) > r*r or moves.setdefault(p, q) != q:
                raise ValueError("inconsistent or unsupported endpoint")
    if len(set(moves.values())) != len(moves):
        raise ValueError("separate endpoints merged")
    joins = {}
    for old, new in zip(raw["contacts"], g["contacts"], strict=True):
        p, q = point(old["point"]), point(new["point"])
        members = set(old["segments"])
        if (old["alternatives"] != new["alternatives"] or old["segments"] != new["segments"]
                or q != moves.get(p, p) or q in joins or "junction" not in new["alternatives"]
                or len(members) < 2 or not members <= lines.keys()):
            raise ValueError("changed contact record")
        joins[q] = members
        for name in members:
            if not 0 <= fraction(lines[name][0], q, lines[name][1]) <= 1:
                raise ValueError("unsupported contact")
    for q in moves.values():
        incident = {k for k, e in lines.items() if q in e}
        if len(incident) > 1 and not incident <= joins.get(q, set()):
            raise ValueError("undeclared endpoint join")
    for i, j in combinations(lines, 2):
        if _intersects(*lines[i], *lines[j]) and not any({i, j} <= ids for ids in joins.values()):
            raise ValueError("unrecorded intersection in witness")
    return lines


def alternatives(case, g):
    """List all declared assignments, including ones without crossing path data."""
    lines = validate(case, g)
    for choices in product(*(c["alternatives"] for c in g["contacts"])):
        internal = {k: [] for k in lines}
        incomplete = False
        for c, choice in zip(g["contacts"], choices, strict=True):
            p = point(c["point"])
            for k in c["segments"]:
                a, b = lines[k]
                if choice == "junction":
                    if p not in (a, b):
                        internal[k].append(p)
                elif choice == "crossing":
                    # An endpoint meeting is not a documented through path.
                    incomplete |= p in (a, b)
                else:
                    raise ValueError("invalid contact alternative")
        if incomplete:
            yield choices, None
            continue
        runs = []
        for name, (a, b) in lines.items():
            marks = sorted(internal[name], key=lambda p: fraction(a, p, b))
            runs.append(Run((a, *marks, b), (name,)))
        yield choices, reduce_runs(runs)
