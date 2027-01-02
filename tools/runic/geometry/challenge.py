"""ARG-25 finite challenge. Only the custodian runs --seal and --release.

The evaluator receives masked.json and commitment.json. After disclosure anyone
can run --check. Nothing here uses forecast outcomes to select a drawing.
"""
import argparse
import json
import secrets
from collections import Counter, defaultdict
from fractions import Fraction as Q
from hashlib import sha256
from itertools import combinations, pairwise, product
from math import isqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
STUDY = ROOT / "docs/ash-runic-geometry/studies/ARG-25"
ALPHABET = (-3, -2, -1, 1, 2, 3)
PAIRS = {-3: (-3, -4), -2: (0, -1), -1: (3, -4),
         1: (3, 4), 2: (0, 1), 3: (-3, 4)}


def _compact(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False)


def _pretty(obj):
    return json.dumps(obj, sort_keys=True, indent=2, allow_nan=False) + "\n"


def symmetries(turns):
    """Identity, mirror, reversal, mirror of reversal, retaining multiplicity."""
    word = tuple(turns)
    neg = tuple(-t for t in word)
    return word, neg, neg[::-1], word[::-1]


def chain(turns):
    """Rational witness. Length is a construction aid, never an observation."""
    points = [(Q(0), Q(0)), (Q(1), Q(0))]
    u, v = Q(1), Q(0)
    for t in turns:
        if type(t) is not int or t not in PAIRS:
            raise ValueError("turn outside the alphabet")
        x, y = PAIRS[t]
        k = 8 * isqrt(x*x + y*y)
        u, v = (u*x-v*y)/k, (u*y+v*x)/k
        a, b = points[-1]
        points.append((a+u, b+v))
    return tuple(points)


def _orient(a, b, c):
    return (b[0]-a[0])*(c[1]-a[1]) - (c[0]-a[0])*(b[1]-a[1])


def _intersect(a, b, c, d):
    for i in (0, 1):
        if max(min(a[i], b[i]), min(c[i], d[i])) > min(max(a[i], b[i]), max(c[i], d[i])):
            return False
    return (_orient(a, b, c)*_orient(a, b, d) <= 0
            and _orient(c, d, a)*_orient(c, d, b) <= 0)


def _distances(points):
    def d2(a, b):
        return (a[0]-b[0])**2 + (a[1]-b[1])**2

    first = d2(points[0], points[1])
    return tuple(d2(a, b)/first for a, b in combinations(points, 2))


def _verify_chain(points):
    """Independent inverse from the witness, including every nonadjacent pair."""
    edges = list(pairwise(points))
    if len(set(points)) != len(points) or len(edges) < 2:
        raise ValueError("collapsed or repeated vertex, or no reference bend")
    for i, (a, b) in enumerate(edges):
        if any(_intersect(a, b, c, d) for c, d in edges[i+2:]):
            raise ValueError("new contact")
    word = []
    for (a, b), (_, c) in pairwise(edges):
        dot = sum((b[j]-a[j])*(c[j]-b[j]) for j in (0, 1))
        det = _orient(a, b, c)
        candidates = [t for t, (x, y) in PAIRS.items()
                      if dot*y == det*x and det*y > 0]
        if len(candidates) != 1:
            raise ValueError("unexpected or degenerate turn")
        word.append(candidates[0])
    return tuple(word)


def _order(seed, domain, items):
    """Independent deterministic orders, including a deterministic tie breaker."""
    def key(word):
        payload = _compact([domain, word]).encode()
        return sha256(seed + payload).digest(), word

    return sorted(items, key=key)


def _partition(seed):
    roots = {min(symmetries(pair)) for pair in product(ALPHABET, repeat=2)}
    if len(roots) != 12:
        raise ValueError("unexpected root symmetry count")
    roots = _order(seed, "root", roots)
    partitions = {"development": [], "evaluation": []}
    occupied = set()
    for index, root in enumerate(roots):
        target = partitions["development" if index < 6 else "evaluation"]
        for family in ("repeat", "reverse"):
            for a, b in sorted(set(symmetries(root))):
                word = (a, b, a, b) if family == "repeat" else (a, b, b, a)
                variants = set(symmetries(word))
                if min(variants) in occupied:
                    continue
                occupied.add(min(variants))
                choices = [w for w in variants if w[0] > 0]
                target.append((family, _order(seed, "end", choices)[0]))

    # Select entire six-completion batches. A collision rejects the whole batch.
    prefixes = product((1, 2, 3), ALPHABET, ALPHABET)
    accepted, skipped = [], []
    for prefix in _order(seed, "prefix", prefixes):
        words = [prefix + (t,) for t in ALPHABET]
        keys = {min(symmetries(w)) for w in words}
        if len(keys) != 6 or occupied.intersection(keys):
            skipped.append(prefix)
            continue
        target = partitions["development" if len(accepted) < 8 else "evaluation"]
        target.extend(("independent", w) for w in words)
        occupied.update(keys)
        accepted.append(prefix)
        if len(accepted) == 16:
            break
    if len(accepted) != 16 or any(len({f for f, w in p}) != 3 for p in partitions.values()):
        raise ValueError("incomplete split, no reseeding")
    details = dict(root_order=roots, accepted_prefixes=accepted, rejected_prefixes=skipped)
    return partitions, details


def _counts(turns):
    counts = Counter(turns)
    return dict(counts={str(t): n for t, n in counts.items()},
                distinct=len(counts), best_hits=max(counts.values()), size=counts.total())


def _groups(partitions):
    """Group by anchored metric congruence, independently of packet encoding."""
    by_metric = defaultdict(list)
    full = set()
    for part, cases in partitions.items():
        for family, word in cases:
            points = chain(word)
            if _verify_chain(points) != word:
                raise ValueError("incorrect witness")
            key = min(_distances(points), _distances(points[::-1]))
            if key in full:
                raise ValueError("duplicate whole drawing across or within partitions")
            full.add(key)
            if part == "evaluation":
                # The attachment fixes the path order. First bend fixes the mirror.
                by_metric[_distances(points[:-1])].append((family, word))
    groups = []
    for cases in by_metric.values():
        prefixes = {w[:-1] for _, w in cases}
        if len(prefixes) != 1:
            raise ValueError("different packet keys for equivalent visible drawings")
        visible, = prefixes
        by_family = {f: _counts(w[-1] for name, w in cases if name == f)
                     for f in sorted({name for name, _ in cases})}
        groups.append(dict(visible=visible, by_family=by_family,
                           **_counts(w[-1] for _, w in cases)))
    return sorted(groups, key=lambda g: g["visible"])


def _produce(seed_hex, salt_hex):
    seed, salt = bytes.fromhex(seed_hex), bytes.fromhex(salt_hex)
    if len(seed) != 32 or len(salt) != 32:
        raise ValueError("seed and salt must each contain 32 bytes")
    parts, split = _partition(seed)
    packets = sorted({w[:-1] for _, w in parts["evaluation"]})
    development = sorted(w for _, w in parts["development"])
    groups = _groups(parts)
    if packets != [g["visible"] for g in groups]:
        raise ValueError("packet coverage differs from metric groups")
    masked = dict(development=development, packets=packets)
    rows = [dict(family=f, visible=w[:-1], turn=w[-1])
            for f, w in sorted(parts["evaluation"])]
    split["development"] = sorted(parts["development"])
    payload = dict(seed=seed_hex, split=split, rows=rows, groups=groups)
    digest = sha256(salt + _compact(dict(masked=masked, answers=payload)).encode()).hexdigest()
    return {"masked.json": _pretty(masked),
            "commitment.json": _pretty(dict(sha256=digest)),
            "answers.json": _pretty(dict(salt=salt_hex, **payload))}


def replay(answers):
    """Regenerate all three files from the unsealed seed and salt."""
    files = _produce(answers["seed"], answers["salt"])
    if _compact(json.loads(files["answers.json"])) != _compact(answers):
        raise ValueError("answer package differs from seed replay")
    return files


def _check(files):
    for name, content in files.items():
        if (STUDY / name).read_bytes() != content.encode():
            raise ValueError(f"challenge mismatch in {name}")


def _write_new(path, content):
    with path.open("xb") as stream:
        stream.write(content.encode())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--seal", type=Path, metavar="PRIVATE_DIR")
    group.add_argument("--release", type=Path, metavar="PRIVATE_DIR")
    group.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.check:
        _check(replay(json.loads((STUDY / "answers.json").read_bytes())))
        return
    private = (args.seal or args.release).resolve()
    if private.is_relative_to(ROOT):
        raise ValueError("custodian directory must be outside the repository")
    if args.seal:
        if any((STUDY / name).exists() for name in ("masked.json", "commitment.json", "answers.json")):
            raise FileExistsError("challenge already registered")
        private.mkdir(mode=0o700)
        seed, salt = secrets.token_hex(32), secrets.token_hex(32)
        _write_new(private / "draw.json", _pretty(dict(seed=seed, salt=salt)))
        files = _produce(seed, salt)
        _write_new(private / "answers.json", files.pop("answers.json"))
        for name, content in files.items():
            _write_new(STUDY / name, content)
    else:
        if not (STUDY / "forecasts.json").is_file():
            raise ValueError("forecasts missing")
        files = replay(json.loads((private / "answers.json").read_bytes()))
        answers = files.pop("answers.json")
        _check(files)
        _write_new(STUDY / "answers.json", answers)


if __name__ == "__main__":
    main()
