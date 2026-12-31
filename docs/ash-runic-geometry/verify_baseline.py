"""Independent finite checks for ASH Runic Geometry. Run from any directory."""

import csv
import json
from collections import Counter
from itertools import combinations, permutations
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parents[1] / "data"


def check(actual, expected, label):
    if actual != expected:
        raise ValueError(f"{label}: expected {expected!r}, got {actual!r}")


def rows(filename):
    with (DATA / filename).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def code_from_basis(basis):
    check(len(basis), 4, "generator row count")
    words = {0: 0}
    for row in basis:
        check(f"{int(row, 2):09b}", row, "nine-bit generator")
        words = {2 * m + bit: w ^ (bit * int(row, 2))
                 for m, w in words.items() for bit in (0, 1)}
    code = set(words.values())
    check(len(code), 16, "distinct words")
    check({w & 2 for w in code}, {0}, "coordinate 8")
    check({w & 1 for w in code}, {0, 1}, "coordinate 9")
    table = rows("codewords.csv")
    check(len(table), 16, "codeword table length")
    check({r["message"]: r["codeword"] for r in table},
          {f"{m:04b}": f"{w:09b}" for m, w in words.items()}, "message encoding")
    return code


def verify_states(code, expected):
    table = rows("ash-state-reference.csv")
    check([int(r["index"]) for r in table], list(range(512)), "state indices")
    representatives = sorted({min(x ^ c for c in code) for x in range(512)})
    check(len(representatives), expected["orbits"], "orbits")
    check(sum(x.bit_count() % 2 == 0 for x in representatives),
          expected["even_orbits"], "even orbits")
    distances = [Counter(), Counter()]
    for x, row in enumerate(table):
        orbit = {x ^ c for c in code}
        rep = min(orbit)
        counts = Counter(v.bit_count() for v in orbit)
        d = min(counts)
        parity = x.bit_count() % 2
        distances[parity][str(d)] += 1
        status = {0: "exact", 1: "corrected"}.get(d, "uncorrectable")
        check(row, dict(index=str(x), bits=f"{x:09b}", hamming_weight=str(x.bit_count()),
                        integrity_valid=str(1 - parity), coset_id=str(representatives.index(rep)),
                        coset_representative=f"{rep:09b}", nearest_code_distance=str(d),
                        nearest_codeword_count=str(counts[d]), decoder_status=status),
              f"state {x}")
    for counts, name in zip(distances, ("even", "odd"), strict=True):
        check(dict(counts), expected[name + "_distance_counts"], name + " distances")


def verify_geometry(code, baseline):
    expected = baseline["expected"]
    points = set(range(1, 8))
    supports = {w: tuple(i for i in sorted(points) if w & (1 << (9 - i)))
                for w in code if w.bit_count() == 4}
    lines = sorted(line for w, line in supports.items() if w & 1)
    check([list(line) for line in lines], baseline["fano_lines"], "lines")
    check(Counter(pair for line in lines for pair in combinations(line, 2)),
          Counter(combinations(sorted(points), 2)), "pair incidence")
    check({support for w, support in supports.items() if not w & 1},
          {tuple(sorted(points.difference(line))) for line in lines}, "complements")
    # Relabel all coordinates 1..7 together, leaving 8 and 9 fixed.
    designs = Counter()
    for perm in permutations(sorted(points)):
        design = frozenset(tuple(sorted(perm[i - 1] for i in line)) for line in lines)
        designs[design] += 1
    check(sum(designs.values()), expected["permutations"], "permutations")
    check(len(designs), expected["distinct_line_sets"], "distinct line sets")
    check(set(designs.values()), {expected["permutations_per_line_set"]}, "multiplicity")
    for triple in combinations(sorted(points), 3):
        hits = sum(count for design, count in designs.items() if triple in design)
        check(hits * 5, expected["permutations"], f"one-fifth control for {triple}")


def main():
    baseline = json.loads((HERE / "baseline.json").read_text(encoding="utf-8"))
    expected = baseline["expected"]
    code = code_from_basis(baseline["generator_rows"])
    check(dict(Counter(str(w.bit_count()) for w in code)), expected["weight_counts"], "weights")
    verify_states(code, expected)
    verify_geometry(code, baseline)
    fixtures = baseline["fixtures"]
    check([case["same_orbit"] for case in fixtures], [False, True], "control outcomes")
    for case in fixtures:
        x, y = (int(case[key], 2) for key in ("left", "right"))
        check(f"{x ^ y:09b}", case["difference"], case["case"])
        check((x ^ y) in code, case["same_orbit"], case["case"])
        reps = [f"{min(v ^ c for c in code):09b}" for v in (x, y)]
        check(reps, case["representatives"], case["case"])
        check(reps[0] == reps[1], case["same_orbit"], case["case"])
    print("PASS: 16 codewords, 512 states, 21 pairs, 5040 permutations, 2 controls")


if __name__ == "__main__":
    main()
