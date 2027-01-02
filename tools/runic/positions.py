"""Compare recorded, gap-free Kylver positions under the ARG-01 endpoint model."""
import argparse
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, product
import json

from . import kylver_witness, position_07_09, position_10_17, position_limits, position_witness
from .scale_geometry import DATA, cases
from .score_bounds import compare
from .score_paths import SCORES, bend_06, fit_segments
from .shape_measures import measure


def select(records):
    """Keep every eligible reader of a position, including one-reader positions."""
    groups, excluded = {}, {}
    for key, case in sorted(records.items()):
        if case["source"] not in ("machine.json", "atlas.json"):
            continue
        reader, form = key.split("/")
        if not form.startswith("G88-A-") or len(reader) != 1:
            raise ValueError("unexpected Kylver key")
        reasons = []
        if case["status"] != "recorded":
            reasons.append(case["status"])
        if case["geometry"]["gaps"]:
            reasons.append("gap")
        if reasons:
            excluded[key] = reasons
        else:
            groups.setdefault(form.removeprefix("G88-A-"), []).append(key)
    return dict(sorted(groups.items())), excluded


def _row(case, saved):
    exact = measure(case["geometry"])
    limits = position_limits.bounds(case)
    row = {}
    for name in SCORES:
        old = saved[name]
        nominal = Fraction(old["nominal"])
        a, b = map(Fraction, old["outer"])
        p, q = map(Fraction, old["attained"])
        lo, hi = limits[name]
        if nominal != exact[name] or not a <= lo <= p <= nominal <= q <= hi <= b:
            raise ValueError("bounds contradict an earlier limit or placement")
        row[name] = dict(nominal=nominal, baseline_outer=(a, b), outer=(lo, hi), attained=(p, q))
    return row


def _check_scores(row, values):
    for name in SCORES:
        lo, hi = row[name]["outer"]
        if not lo <= values[name] <= hi:
            raise ValueError("constructed score outside the revised interval")


def repeat_placements(records):
    """One simultaneous score target for every reader at each repeated position."""
    # Direct overlays across packets at 07 and 11 require the same crop.
    groups, _ = select(records)
    crops = {}
    for name in {records[k]["source"] for keys in groups.values() for k in keys}:
        raw = json.loads((DATA / name).read_text(encoding="utf-8"))
        for reader, packet in raw.get("readers", raw).items():
            for case in packet["cases"]:
                crops[reader + "/" + case["form_id"]] = case["sha256"]
    for keys in groups.values():
        if len({crops[k] for k in keys}) != 1:
            raise ValueError("different crops at one position")

    placed = kylver_witness.witness(records)
    for reader in "CD":
        key = reader + "/G88-A-06"
        placed[key] = bend_06(key, records[key])
    for left, right in (("C/G88-A-09", "D/G88-A-09"), ("A/G88-A-11", "D/G88-A-11"),
                        ("E/G88-A-17", "F/G88-A-17")):
        placed[left] = fit_segments(records[left], records[right])
        placed[right] = records[right]["geometry"]
        if placed[left] is None:
            raise ValueError("unsupported same-position target")
    return placed


def _within(groups, records, rows):
    placed = repeat_placements(records)
    result = {}
    for pos, keys in groups.items():
        if len(keys) == 1:
            result[pos] = dict(pairs=0, joint="single reading")
            continue
        scores = []
        for k in keys:
            values = measure(placed[k])
            _check_scores(rows[k], values)
            scores.append(tuple(values[n] for n in SCORES))
        if len(set(scores)) != 1:
            raise ValueError("no common target for all readings")
        result[pos] = dict(pairs=len(keys)*(len(keys)-1)//2, joint="attainable",
                           direction=scores[0][0], hull=scores[0][1])
    return result


def reading_pair(left, right, witness=False):
    flags = {name: compare(left[name], right[name]) for name in SCORES}
    baseline = any(left[n]["baseline_outer"][1] < right[n]["baseline_outer"][0] or
                   right[n]["baseline_outer"][1] < left[n]["baseline_outer"][0] for n in SCORES)
    separated = "separated" in flags.values()
    if witness:
        if separated:
            raise ValueError("collision contradicts separation")
        flags.update(direction="attainable", hull="attainable")
    return dict(**flags, baseline="separated" if baseline else "unresolved",
                joint="collision" if witness else "separated" if separated else "unresolved")


def group_pair(pairs):
    """Quantify over the union of readings. Never intersect or average their limits."""
    if not pairs:
        raise ValueError("empty comparison")
    flags = [p["joint"] for p in pairs.values()]
    joint = "unresolved"
    if "collision" in flags:
        joint = "collision"
    elif all(v == "separated" for v in flags):
        joint = "separated"
    baseline = all(p["baseline"] == "separated" for p in pairs.values())
    alone = [n for n in SCORES if all(p[n] == "separated" for p in pairs.values())]
    return dict(baseline="separated" if baseline else "unresolved", joint=joint,
                sufficient_alone=alone, pairs=pairs)


def _counts(entries):
    return dict(total=len(entries), baseline_separated=sum(p["baseline"] == "separated" for p in entries),
                **dict(sorted(Counter(p["joint"] for p in entries).items())))


def audit():
    records, hashes = cases()
    source = (DATA / "bounds.json").read_bytes()
    previous = json.loads(source)
    if previous["inputs_sha256"] != hashes:
        raise ValueError("replay endpoint study before comparing positions")
    groups, excluded = select(records)
    rows = {k: _row(records[k], previous["records"][k]) for keys in groups.values() for k in keys}
    within = _within(groups, records, rows)
    witnesses = {"06-24": position_witness.certificate(records),
                 "07-09": position_07_09.certificate(records),
                 "10-17": position_10_17.certificate(records)}
    collisions = set()
    for key, example in witnesses.items():
        a, b = key.split("-")
        for i in ("left", "subdivided"):
            for j in ("right", "other"):
                if i in example and j in example:
                    left, right = example[i], example[j]
                    if left not in groups[a] or right not in groups[b]:
                        raise ValueError("witness outside selected pairs")
                    _check_scores(rows[left], example)
                    _check_scores(rows[right], example)
                    collisions.add((left, right))
    between = {}
    for a, b in combinations(groups, 2):
        pairs = {i[0] + "/" + j[0]: reading_pair(rows[i], rows[j], (i, j) in collisions)
                 for i, j in product(groups[a], groups[b])}
        between[a + "-" + b] = group_pair(pairs)
    if {k for k, g in between.items() if g["joint"] == "collision"} != witnesses.keys():
        raise ValueError("witness outside selected pairs")
    summary = dict(
        readings=len(rows), positions=len(groups), same_position_pairs=sum(p["pairs"] for p in within.values()),
        reading_pairs=_counts([p for g in between.values() for p in g["pairs"].values()]),
        position_pairs=_counts(list(between.values())),
        excluding_11=_counts([v for k, v in between.items() if "11" not in k.split("-")]),
        repeated_only=_counts([v for k, v in between.items() if all(len(groups[p]) > 1 for p in k.split("-"))]))
    return dict(use="ARG-01 Kylver development only", bounds_sha256=sha256(source).hexdigest(),
                groups=groups, excluded=excluded, summary=summary, within=within,
                records=rows, between=between, witnesses=witnesses)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--pair", help="two distinct position numbers, for example 06-24")
    mode.add_argument("--witness", action="store_true", help="show all exact joint constructions")
    args = parser.parse_args()
    report = audit()
    if args.pair is not None:
        if args.pair not in report["between"]:
            parser.error("unknown pair, use two distinct positions in ascending order such as 06-24")
        report = report["between"][args.pair]
    elif args.witness:
        report = report["witnesses"]
    output = json.dumps(report, default=str, indent=2) + "\n"
    if args.check:
        if (DATA / "positions.json").read_text(encoding="utf-8") != output:
            raise SystemExit("positions.json differs from replay")
        print(f"Verified {len(report['groups'])} positions and {len(report['between'])} comparisons")
    else:
        print(output, end="")


if __name__ == "__main__":
    main()
