"""Machine replay of ARG-25 with backward word matching and parity equations."""
from collections import Counter
from itertools import permutations

# Parity rows from the canonical specification, spelled out independently.
CHECKS = (0b111100000, 0b110011000, 0b101010100, 0b000000010, 0b011010001)
ALPHABET = (-3, -2, -1, 1, 2, 3)
FAMILIES = ("repeat", "reverse", "independent")


def _bits(word):
    """Use only line bearings and the sign of each turn's cosine.

    The 1/8 step bound puts all later points strictly off a previous line.
    A repeated bearing therefore always corresponds to distinct supports.
    """
    bends = set(map(abs, word))
    u, v = 1, 0
    bearings = [(u, v)]
    parallel = False
    for t in word:
        x = {1: 3, 2: 0, 3: -3}[abs(t)]
        y = (1 if t > 0 else -1) * (1 if x == 0 else 4)
        u, v = u*x-v*y, u*y+v*x
        parallel |= any(a*v == b*u for a, b in bearings)
        bearings.append((u, v))
    # Open simple chains have no branch, crossing or cycle.
    payload = [3 in bends, 1 in bends, 2 in bends, 0, 0, 0, parallel, 0]
    return tuple(map(int, payload + [sum(payload) % 2]))


def _matches(visible, development):
    """Compare backwards from each possible successor, one turn at a time."""
    local, linked, longest, origins = Counter(), Counter(), -1, set()
    for original in development:
        for direction in (1, -1):
            for sign in (1, -1):
                w = [sign * turn for turn in original[::direction]]
                for j, successor in enumerate(w):
                    local[successor] += 1
                    k = 0
                    while k < j and k < len(visible) and visible[-k-1] == w[j-k-1]:
                        k += 1
                    if k > longest:
                        linked.clear()
                        origins.clear()
                        longest = k
                    if k == longest:
                        linked[successor] += 1
                        origins.add(tuple(original))
    if set(local) != set(ALPHABET):
        raise ValueError("development does not cover all candidate turns")
    ref = list(next(iter(origins))) if longest > 0 and len(origins) == 1 else None
    return local, linked, ref


def _pass_bits(delta):
    """Bit j marks whether the j-th global relabeling passes the syndrome test."""
    if not any(delta):
        return 0
    result = 0
    for j, perm in enumerate(permutations(range(7))):
        value = 0
        for pos in perm + (7, 8):
            value = 2*value + delta[pos]
        if not any((value & row).bit_count() % 2 for row in CHECKS):
            result |= 1 << j
    return result


def _winners(counts, allowed):
    best = max((counts[t] for t in allowed), default=None)
    return sorted(t for t in allowed if counts[t] == best)


def check(masked, forecasts, answers, hits):
    """Raise on any mismatched forecast, reference, denominator or ASH hit."""
    packets = {tuple(row["visible"]): row for row in forecasts["packets"]}
    if (len(packets) != len(forecasts["packets"])
            or sorted(packets) != sorted(map(tuple, masked["packets"]))):
        raise ValueError("forecast packet coverage")
    # Bit sets represent all 5,040 permutations together. Tied candidates
    # both block a unique credit, including ties at zero development count.
    passes = {}
    win = {}
    for visible, f in packets.items():
        local, linked, ref = _matches(visible, masked["development"])
        if ref != f["reference"]:
            raise ValueError(f"reference mismatch for {visible}")
        if (f["local_counts"] != [local[t] for t in ALPHABET]
                or f["linked_counts"] != [linked[t] for t in ALPHABET]):
            raise ValueError(f"turn frequency mismatch for {visible}")
        words = {t: _bits(visible+(t,)) for t in ALPHABET}
        expected = ["".join(map(str, words[t])) for t in ALPHABET]
        ref_word = "".join(map(str, _bits(ref))) if ref else None
        if f["candidate_words"] != expected or f["reference_word"] != ref_word:
            raise ValueError(f"state mismatch for {visible}")
        eligible = dict.fromkeys(ALPHABET, 0)
        if ref:
            for t in ALPHABET:
                delta = tuple(a ^ b for a, b in zip(_bits(ref), words[t], strict=True))
                if delta not in passes:
                    passes[delta] = _pass_bits(delta)
                eligible[t] = passes[delta]
        canonical = [t for t, bitset in eligible.items() if bitset & 1]
        for method, scores, choices in (("local", local, ALPHABET),
                                        ("linked", linked, ALPHABET),
                                        ("ash", linked, canonical)):
            if sorted(f[method]) != _winners(scores, choices):
                raise ValueError(f"{method} mismatch for {visible}")
        for t in ALPHABET:
            unique = eligible[t]
            for other in ALPHABET:
                if t != other and linked[other] >= linked[t]:
                    unique &= ~eligible[other]
            win[visible, t] = unique

    if {tuple(r["visible"]) for r in answers["rows"]} != set(packets):
        raise ValueError("answer coverage")
    by_family = [Counter() for _ in FAMILIES]
    for row in answers["rows"]:
        bitset = win[tuple(row["visible"]), row["turn"]]
        by_family[FAMILIES.index(row["family"])][bitset] += 1
    if len(hits) != 5040 or any(not family for family in by_family):
        raise ValueError("relabeling or family coverage")
    for j, reported in enumerate(hits):
        observed = tuple(sum(n for bits, n in family.items() if bits & (1 << j))
                         for family in by_family)
        if observed != tuple(reported):
            raise ValueError(f"ASH unique-hit mismatch for permutation {j}")
