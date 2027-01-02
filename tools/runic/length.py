"""Total corrected length divided by diameter on the eight Kylver positions."""
import argparse
from fractions import Fraction as Q
from hashlib import sha256
from itertools import combinations
import json
from math import isqrt

from . import length_bounds, positions
from .endpoint_model import sqrt_up, vertices
from .scale_geometry import DATA, cases, number
from .shape_measures import measure


def _squared(p, q):
    return sum((x-y)**2 for x, y in zip(p, q, strict=True))


def terms(geometry):
    """Exact R as a sum of square roots of rational numbers, one per run."""
    runs = [tuple(tuple(map(number, p)) for p in s["ends"]) for s in geometry["segments"]]
    lengths = [_squared(a, b) for a, b in runs]
    if not lengths or not all(lengths):
        raise ValueError("positive corrected lengths required")
    points = {p for edge in runs for p in edge}
    diameter = max(_squared(a, b) for a, b in combinations(points, 2))
    return sorted(x/diameter for x in lengths)


def same_sum(a, b):
    """Certify equality by cancelling terms with a rational root ratio."""
    groups = {}
    for sign, values in ((1, a), (-1, b)):
        for term in values:
            if term <= 0:
                raise ValueError("positive radicand required")
            for base in groups:
                ratio = Q(term, base)
                multiplier = Q(isqrt(ratio.numerator), isqrt(ratio.denominator))
                if multiplier**2 == ratio:
                    groups[base] += sign*multiplier
                    break
            else:
                groups[term] = sign
    return not any(groups.values())


def _root(x, unit):
    hi = sqrt_up(x, unit)
    return (hi if hi*hi == x else hi-unit/(1 << 20)), hi


def _record(case):
    # Separate numerator and denominator bounds are descriptive only.
    t = terms(case["geometry"])
    roots = [_root(x, 1) for x in t]
    nominal = tuple(sum(axis) for axis in zip(*roots))
    sites, edges = vertices(case)
    unit = max(r for p, r in sites) or 1

    def interval(i, j):
        (p, r), (q, s) = sites[i], sites[j]
        lo, hi = _root(_squared(p, q), unit)
        return max(Q(0), lo-r-s), hi+r+s

    low, high = (sum(axis) for axis in zip(*(interval(*e) for e in edges)))
    a, b = (max(axis) for axis in zip(*(interval(i, j) for i, j in combinations(range(len(sites)), 2))))
    outer = (low/b, min(Q(len(t)), high/a) if a else Q(len(t)))
    if len(t) == 1:
        outer = (Q(1), Q(1))
    return dict(terms=t, nominal_interval=nominal, outer=outer)


def _within(groups, records, earlier):
    placed = positions.repeat_placements(records)
    result = {}
    for pos, keys in groups.items():
        if len(keys) == 1:
            result[pos] = dict(joint="single reading", pairs=0)
            continue
        target = terms(placed[keys[0]])
        for key in keys:
            values = measure(placed[key])
            if (any(values[s] != earlier[pos][s] for s in ("direction", "hull"))
                    or not same_sum(target, terms(placed[key]))):
                raise ValueError("joint within-position placement failed")
        result[pos] = dict(joint="attainable", pairs=earlier[pos]["pairs"], common_terms=target)
    return result


def _certificates(groups, records):
    certs = {}
    for a, b, h, k in (("06", "24", 1, Q(67, 25)), ("07", "09", 6, Q(117, 100))):
        details = {key: length_bounds.contrast(records[key], h, k, pos == a)
                   for pos in (a, b) for key in groups[pos]}
        certs[a+"-"+b] = dict(method="R² − h H", h=h, k=k, records=details)
    details = {key: length_bounds.quadrilateral(records[key], pos == "17")
               for pos in ("10", "17") for key in groups[pos]}
    certs["10-17"] = dict(method="cross and fork", records=details)
    return certs


def audit():
    earlier = positions.audit()
    raw = (DATA / "positions.json").read_bytes()
    if json.loads(raw) != json.loads(json.dumps(earlier, default=str)):
        raise ValueError("replay positions.json before testing length")
    records = cases()[0]
    groups = earlier["groups"]
    rows = {k: _record(records[k]) for keys in groups.values() for k in keys}
    within = _within(groups, records, earlier["within"])
    certs = _certificates(groups, records)
    between = {}
    for name, old in earlier["between"].items():
        proof = "direction or hull"
        if name in certs:
            proof = certs[name]["method"]
        elif old["joint"] != "separated":
            raise ValueError("missing separation proof")
        between[name] = dict(earlier=old["joint"], joint="separated", proof=proof,
                             reader_pairs=len(old["pairs"]))
    return dict(use="ARG-01 Kylver development only", positions_sha256=sha256(raw).hexdigest(),
                groups=groups, records=rows, within=within, between=between, certificates=certs,
                summary=dict(readings=len(rows), positions=len(groups),
                             repeated=sum(v["joint"] == "attainable" for v in within.values()),
                             within_pairs=sum(v["pairs"] for v in within.values()),
                             separated_positions=len(between),
                             separated_readings=sum(v["reader_pairs"] for v in between.values())))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--proof", choices=("06-24", "07-09", "10-17"))
    args = parser.parse_args()
    report = audit()
    if args.proof:
        report = report["certificates"][args.proof]
    output = json.dumps(report, default=str, indent=2, ensure_ascii=False) + "\n"
    if args.check:
        if (DATA / "length.json").read_text(encoding="utf-8") != output:
            raise SystemExit("length.json differs from replay")
        print("Verified Kylver length comparisons", report["summary"])
    else:
        print(output, end="")


if __name__ == "__main__":
    main()
