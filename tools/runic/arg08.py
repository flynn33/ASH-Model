"""ARG-08 three groups of eight and an exact conditional randomization distribution."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
import json
from math import comb, factorial, prod

from .arg03 import MESSAGES, code, describe, digest, display, label


def subcode():
    filtered = {w for w in MESSAGES if not w & 1}
    span = {0}
    for row in code.GENERATOR_MATRIX[:3]:
        word = int(display(row), 2)
        span |= {x ^ word for x in span}
    if filtered != span or len(span) != 8 or any(w.bit_count() != 4 for w in span if w):
        raise ValueError("subcode differs from generator span")
    return frozenset(span)


K = subcode()


def translate(x):
    return frozenset(x ^ k for k in K)


def _score(counts):
    return sum(comb(n, 2) for n in counts)


def _allocations(n, capacities):
    """Assignments of n labelled identities to three bins with the given counts."""
    for a in range(min(n, capacities[0])+1):
        for b in range(min(n-a, capacities[1])+1):
            c = n-a-b
            if c <= capacities[2]:
                yield (a, b, c), comb(n, a)*comb(n-a, b)


def _combine(left, right, caps):
    result = Counter()
    for ((a, b, c), s), u in left.items():
        for ((x, y, z), t), v in right.items():
            if a+x <= caps[0] and b+y <= caps[1] and c+z <= caps[2]:
                result[(a+x, b+y, c+z), s+t] += u*v
    return result


def _histogram(words, capacities):
    """A hit is a same-translate pair minus a repeated-state pair in one bin."""
    cosets = defaultdict(Counter)
    for word in words:
        cosets[min(translate(word))][word] += 1
    start = Counter({((0, 0, 0), 0): 1})
    total = start
    for frequencies in cosets.values():
        partial = start
        for n in frequencies.values():
            by_state = {(counts, -_score(counts)): w for counts, w in _allocations(n, capacities)}
            partial = _combine(partial, by_state, capacities)
        by_coset = {(counts, _score(counts)+penalty): w for (counts, penalty), w in partial.items()}
        total = _combine(total, by_coset, capacities)
    histogram = Counter({s: w for (counts, s), w in total.items() if counts == capacities})
    if histogram.total() != factorial(len(words)) // prod(factorial(k) for k in capacities):
        raise ValueError("lost identity assignments")
    return histogram


def _group(ids, words):
    available = {k: words[k] for k in ids if k in words}
    missing = [i for i, k in enumerate(ids, 1) if k not in available]
    incompatible, collisions = [], []
    hits = 0
    for a, b in combinations(available, 2):
        delta = available[a] ^ available[b]
        if not delta:
            collisions.append([a, b])
        elif delta not in K:
            incompatible.append([a, b])
        else:
            hits += 1
    targets = {min(translate(x)) for x in available.values()}
    alternatives = {f"{t:09b}": [f"{w:09b}" for w in sorted(translate(t)-set(available.values()))]
                    for t in sorted(targets)}
    status = "refuted" if incompatible or collisions else "unresolved" if missing else "exact"
    return dict(ids=list(ids), status=status, missing_positions=missing, collisions=collisions,
                incompatible=incompatible, missing_by_translate=alternatives, S=hits, measured=len(available))


def analyze(groups, states):
    """One specified reading. Keep missing positions fixed and shuffle measured identities."""
    if len(groups) != 3 or any(len(group) != 8 for group in groups):
        raise ValueError("need three groups of eight positions")
    ids = [label(i) for group in groups for i in group if i is not None]
    if len(ids) != len(set(ids)) or not set(ids) <= states.keys():
        raise ValueError("repeated or undeclared identity")
    words = {i: int(describe(states[i])["state"], 2) for i in ids if states[i] is not None}
    rows = [_group(group, words) for group in groups]
    # Two compatible partial groups sharing a translate cannot both be completed distinctly.
    repeated = []
    for (i, a), (j, b) in combinations(enumerate(rows, 1), 2):
        if a["status"] != "refuted" and b["status"] != "refuted":
            for anchor in a["missing_by_translate"].keys() & b["missing_by_translate"].keys():
                repeated.append(dict(groups=[i, j], representative=anchor))
    statuses = {r["status"] for r in rows}
    status = "refuted" if repeated or "refuted" in statuses else "exact" if statuses == {"exact"} else "unresolved"
    caps = tuple(r["measured"] for r in rows)
    s, n = sum(r["S"] for r in rows), _score(caps)
    hist = _histogram(list(words.values()), caps)
    tail = sum(weight for score, weight in hist.items() if score >= s)
    partial = dict(N=n, S=s, eligible_slots=list(caps), assignments=hist.total(), ties=hist[s],
                   upper_tail=str(Fraction(tail, hist.total())) if n else None,
                   histogram={str(k): hist[k] for k in sorted(hist)})
    return dict(input_sha256=digest(dict(groups=groups, states=states)), status=status,
                groups=rows, repeated_translates=repeated, partial=partial)


if __name__ == "__main__":
    groups = [[f"{anchor:02}-{i}" for i in range(8)] for anchor in (0, 3, 5)]
    states = {key: f"{word:09b}" for group, anchor in zip(groups, (0, 3, 5))
              for key, word in zip(group, sorted(translate(anchor)))}
    result = analyze(groups, states)
    print(json.dumps({"synthetic": result["status"], **result["partial"]}, indent=2))
