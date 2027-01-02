"""ARG-11 agreement and conditional label permutations for invented relations."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, permutations
import json

from .arg03 import MESSAGES, describe, digest, label


def agreement(labels):
    """Cohen's kappa on jointly labelled examples. Preserve abstention counts."""
    complete = [(a, b) for a, b in labels if a is not None and b is not None]
    n = len(complete)
    actual = chance = kappa = None
    if n:
        left, right = map(Counter, zip(*complete))
        actual = Fraction(sum(a == b for a, b in complete), n)
        chance = Fraction(sum(v*right[k] for k, v in left.items()), n*n)
        if chance != 1:
            kappa = str((actual-chance)/(1-chance))
    return dict(paired=n, abstentions=len(labels)-n, raw=str(actual) if n else None,
                chance=str(chance) if n else None, kappa=kappa)


def lock(design):
    """Validate and hash the two original annotations without accessing states."""
    if set(design) != {"categories", "strata", "readers", "relations"}:
        raise ValueError("unexpected label input")
    readers = [label(r) for r in design["readers"]]
    categories = [label(c) for c in design["categories"]]
    if len(readers) != 2 or readers[0] == readers[1] or not categories or len(categories) != len(set(categories)):
        raise ValueError("need two distinct readers and unique categories")
    for k, group in design["strata"].items():
        label(k)
        label(group)
    seen = set()
    for row in design["relations"]:
        if set(row) != {"id", "source", "target", "family", "labels"}:
            raise ValueError("unexpected relation fields")
        key = label(row["id"])
        ids = {row["source"], row["target"]}
        if key in seen or len(ids) != 2 or not ids <= design["strata"].keys():
            raise ValueError("duplicate example or unknown identities")
        label(row["family"])
        if len(row["labels"]) != 2 or any(c is not None and c not in categories for c in row["labels"]):
            raise ValueError("unknown category or missing annotation")
        seen.add(key)
    return digest(design)


def _shuffles(groups, mapping):
    """Map each identity once, then apply that mapping to every incident relation."""
    if not groups:
        yield mapping
        return
    first, *rest = groups
    for targets in permutations(first):
        yield from _shuffles(rest, {**mapping, **dict(zip(first, targets))})


def _operator(row, words):
    w = words[row["source"]] ^ words[row["target"]]
    return w if w and w in MESSAGES else None


def _category(rows, words, strata):
    accepted = []
    excluded = []
    for a, b in combinations(rows, 2):
        reason = None
        if {a["source"], a["target"]} & {b["source"], b["target"]}:
            reason = "shared identity"
        elif a["family"] == b["family"]:
            reason = "shared provenance"
        if reason:
            excluded.append(dict(examples=[a["id"], b["id"]], reason=reason))
        else:
            accepted.append((a["id"], b["id"]))

    def score(operators):
        return sum(operators[i] is not None and operators[i] == operators[j] for i, j in accepted)

    observed = {r["id"]: _operator(r, words) for r in rows}
    n, hits = len(accepted), score(observed)
    result = dict(examples=len(rows), N=n, S=hits, rate=None, upper_tail=None,
                  rejected_operators=[k for k, v in observed.items() if v is None], excluded=excluded)
    if n:
        hist = Counter()
        for mapping in _shuffles(list(strata.values()), {}):
            moved = {a: words[b] for a, b in mapping.items()}
            hist[score({r["id"]: _operator(r, moved) for r in rows})] += 1
        tail = sum(c for s, c in hist.items() if s >= hits)
        mean = Fraction(sum(s*c for s, c in hist.items()), hist.total())
        result.update(rate=str(Fraction(hits, n)), upper_tail=str(Fraction(tail, hist.total())),
                      mean=str(mean), excess=str(hits-mean), ties=hist[hits],
                      histogram={str(s): hist[s] for s in sorted(hist)})
    return result


def analyze(design, expected_digest, states):
    if lock(design) != expected_digest or states.keys() != design["strata"].keys():
        raise ValueError("changed label lock or identity set")
    words = {k: int(describe(w)["state"], 2) for k, w in states.items()}
    strata = defaultdict(list)
    for k, s in design["strata"].items():
        strata[s].append(k)
    rows = design["relations"]
    pairs = [r["labels"] for r in rows]
    categories = design["categories"]
    consensus = {c: _category([r for r in rows if tuple(r["labels"]) == (c, c)], words, strata)
                 for c in categories}
    sensitivity = {}
    for i, reader in enumerate(design["readers"]):
        sensitivity[reader] = {}
        for c in categories:
            subset = [r for r in rows if r["labels"][i] == c]
            result = _category(subset, words, strata)
            sensitivity[reader][c] = {k: result[k] for k in ("examples", "N", "S", "rate")}
    return dict(label_sha256=expected_digest, agreement=agreement(pairs), consensus=consensus,
                strata={k: len(v) for k, v in strata.items()}, reader_sensitivity=sensitivity)


def controls():
    rows = [("a", "b", "I", "red", "red"), ("c", "d", "II", "red", "red"),
            ("a", "c", "III", "red", "red"), ("e", "f", "I", "red", "red"),
            ("e", "g", "III", "blue", "blue"), ("b", "h", "IV", "blue", "blue"),
            ("f", "h", "V", "red", "blue"), ("c", "e", "VI", "blue", None)]
    return dict(categories=["red", "blue", "green"], strata=dict(zip("abcdefgh", "11122234")),
                readers=["fixture-A", "fixture-B"],
                relations=[dict(id=str(i), source=x, target=y, family=f, labels=[a, b])
                           for i, (x, y, f, a, b) in enumerate(rows)])


def audit():
    fixture = controls()
    sealed = lock(fixture)
    states = {key: f"{word:09b}" for key, word in zip("abcdefgh", (0, 340, 3, 343, 12, 12, 0, 9))}
    return dict(undefined=agreement([("red", "red")]), **analyze(fixture, sealed, states))


if __name__ == "__main__":
    print(json.dumps({"synthetic": audit()}, indent=2))
