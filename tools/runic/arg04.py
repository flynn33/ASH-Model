"""ARG-04 global label permutations, exact incidence check and sample comparisons."""
from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import combinations, permutations
import json

from .arg03 import MESSAGES, audit, control_rows

POINTS = tuple(range(1, 8))
LINES = frozenset(tuple(i for i in POINTS if w & (1 << (9-i)))
                  for w in MESSAGES if w & 1 and w.bit_count() == 4)


def _cover(edges, chosen):
    """Independent exact cover of all 21 pairs by seven unordered triples."""
    if not edges:
        yield frozenset(chosen)
        return
    a, b = min(edges)
    for c in POINTS:
        line = tuple(sorted((a, b, c)))
        pairs = set(combinations(line, 2))
        if pairs <= edges:
            yield from _cover(edges - pairs, chosen + [line])


@cache
def designs():
    """For each permutation of the measurements, find the preimage of the line set."""
    multiplicity = Counter()
    order = []
    for perm in permutations(POINTS):
        inverse = {target: source for source, target in zip(POINTS, perm)}
        design = frozenset(tuple(sorted(inverse[p] for p in line)) for line in LINES)
        order.append(design)
        multiplicity[design] += 1
    independent = tuple(_cover(set(combinations(POINTS, 2)), []))
    if (len(independent) != 30 or len(multiplicity) != 30 or set(multiplicity.values()) != {168}
            or set(independent) != set(multiplicity)):
        raise ValueError("permutation designs disagree with exact covers")
    return tuple(order), independent


def global_null(triples, *, trace=False):
    """Score every event under the same permutation, retaining all multiplicities."""
    events = Counter()
    for triple in triples:
        if (len(triple) != 3 or any(type(i) is not int or i not in POINTS for i in triple)
                or len(set(triple)) != 3):
            raise ValueError("need three distinct mutable features")
        events[tuple(sorted(triple))] += 1
    n = events.total()
    order, independent = designs()
    scores = {design: sum(events[t] for t in design) for design in independent}
    values = [scores[design] for design in order]
    histogram = Counter(values)
    # Recount over exact covers, counting occurrences directly from the data.
    covers = Counter(sum(count for t, count in events.items() if t in design) for design in independent)
    if histogram != Counter({s: 168*c for s, c in covers.items()}) or 5*sum(values) != n*len(values):
        raise ValueError("global permutation histogram or mean failed")
    observed = values[0]
    tail = sum(s >= observed for s in values)
    rate = Fraction(observed, n) if n else None
    result = dict(status="informative" if n else "uninformative", N=n, S=observed,
                  permutations=len(values), designs=len(independent), mean=str(Fraction(n, 5)),
                  excess=str(observed-Fraction(n, 5)), rate=str(rate) if n else None,
                  rate_excess=str(rate-Fraction(1, 5)) if n else None, ties=histogram[observed],
                  tail_count=tail if n else None, upper_tail=str(Fraction(tail, len(values))) if n else None,
                  histogram={str(k): histogram[k] for k in sorted(histogram)})
    if trace:
        result["counts_by_permutation"] = values
    return result


def compare(rows, *, encoding, slots, trace=False):
    data = audit(rows, slots=slots, encoding=encoding)
    eligible, triples, exclusions = [], [], Counter()
    for row in data["pairs"]:
        if not row["eligible"]:
            cause = row["category"]
            if cause == "other":
                cause = "bit 8" if 8 in row["support"] else f"k={row['mutable_changes']}"
            exclusions[cause] += 1
            continue
        # A four-bit mutable difference hits iff its three-point complement is a line.
        support = set(row["support"]).intersection(POINTS)
        triple = tuple(sorted(support if len(support) == 3 else set(POINTS)-support))
        if (triple in LINES) != row["same_orbit"]:
            raise ValueError("line and orbit outcomes disagree")
        eligible.append(row)
        triples.append(triple)
    result = global_null(triples, trace=trace)
    result.update(input_sha256=data["input_sha256"], exclusions=dict(sorted(exclusions.items())),
                  eligible=eligible)
    return result


def compare_samples(primary, matched, replication, *, strata):
    """Use preassigned control slots. A matched pair of slots must share its stratum."""
    samples = dict(primary=primary, matched=matched, replication=replication)
    families = set()
    for sample in samples.values():
        if sample["encoding"] != primary["encoding"] or sample["slots"] != primary["slots"]:
            raise ValueError("changed encoding or slots")
        used = {r["family"] for r in sample["rows"] if r["state"] is not None}
        if used & families:
            raise ValueError("dependent source families across samples")
        families.update(used)
    if set(strata) != set(primary["slots"]):
        raise ValueError("missing matching stratum")
    accepted = {role: {r["identity"] for r in sample["rows"] if r["state"] is not None}
                for role, sample in samples.items()}
    shared = accepted["primary"] & accepted["matched"]
    for key in shared:
        a, b = strata[key]
        if a != b or len(a) != 3 or any(v is None for v in a):
            raise ValueError("unmatched stroke count, orientation or junction count")
    restricted = []
    for role, sample in samples.items():
        if role != "replication":
            rows = [r if r["identity"] in shared or r["state"] is None else
                    dict(r, state=None, reason="no measured counterpart") for r in sample["rows"]]
            restricted.append(compare(**dict(sample, rows=rows)))
    return dict(samples={role: compare(**sample) for role, sample in samples.items()},
                shared_slots=sorted(shared), unmatched=sorted(set(primary["slots"])-shared),
                primary_matched_subset=restricted[0], controls_matched_subset=restricted[1])


if __name__ == "__main__":
    result = compare(**control_rows())
    print(json.dumps({"synthetic": {k: v for k, v in result.items() if k != "eligible"}}, indent=2))
