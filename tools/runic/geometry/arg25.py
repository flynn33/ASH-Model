"""Forecast with only visible turns and development windows, then score after release."""
from collections import Counter, defaultdict
from fractions import Fraction as Q
from functools import lru_cache
from itertools import pairwise, permutations, product
import json

from ..angles.controls import BRANCHES
from ..angles.sectors import angle, vector
from .arg21 import Graph, drawings, variants
from .arg24 import ORDER, feature, permute, translated
from .challenge import ALPHABET, PAIRS, chain, replay, symmetries, _verify_chain
from .release import ROOT, STUDIES, cli, digest, encode, table, verify

STUDY = STUDIES / "ARG-25"
FAMILIES = ("repeat", "reverse", "independent")
METHODS = ("local", "linked", "ash")


def read(name):
    return json.loads((STUDY/name).read_bytes())


def controls():
    quad, = (g for k, g in drawings().items() if "-22:" in k)
    directions = [vector(*r) for r in quad.runs]
    turns = [angle(a, b) for a, b in pairwise(directions + directions[:1])]
    a, b = 1, 0
    for c, d in turns[:3]:
        a, b = a*c-b*d, a*d+b*c
    if angle((a, b), (1, 0)) != turns[-1]:
        raise ValueError("closure identity failed")
    # In the branch frame, y intervals are separated since |dy| <= 4/5.
    choices = defaultdict(set)
    for row in product(BRANCHES, repeat=5):
        if any(not 0 < x < 4 or abs(y) >= 1 for x, y in row):
            raise ValueError("branch left its allotted band")
        choices[row[:-1]].add(angle((0, 1), row[-1]))
    if len(choices) != 625 or any(len(v) != 5 for v in choices.values()):
        raise ValueError("independent branch ambiguity lost")
    return dict(forced=turns[-1], visible=turns[:3], branch_masks=len(choices), branch_answers=5)


def windows(development):
    index = defaultdict(lambda: (Counter(), set()))
    for name in development:
        for word in symmetries(name):
            for end, turn in enumerate(word):
                for start in range(end+1):
                    counts, drawings = index[word[start:end]]
                    counts[turn] += 1
                    drawings.add(tuple(name))
    return index


def rank(scores, candidates=ALPHABET):
    if not candidates:
        return []
    best = max(scores[i] for i in candidates)
    return [i for i in candidates if scores[i] == best]


def geometry(visible, index):
    v = tuple(visible)
    suffix = next(v[i:] for i in range(len(v)+1) if v[i:] in index)
    counts, names = index[suffix]
    ref = next(iter(names)) if suffix and len(names) == 1 else None
    return suffix, counts, names, ref


@lru_cache(maxsize=None)
def state(turns):
    points = chain(turns)
    if _verify_chain(points) != turns:
        raise ValueError("illegal completion")
    graph = Graph(tuple(pairwise(points)))
    result = feature(graph)
    # Shorten only the final ray. All possible extensions before the first new
    # contact have the same supporting line, direction, bend and open topology.
    a, b = points[-2:]
    mid = tuple((x+y)/2 for x, y in zip(a, b, strict=True))
    if feature(Graph(tuple(pairwise((*points[:-1], mid))))) != result:
        raise ValueError("tip-dependent state")
    if any(feature(g) != result for _, g in variants(graph)):
        raise ValueError("feature depends on frame")
    return result


@lru_cache(maxsize=None)
def keep(source, target, order):
    if source == target:
        return "collision"
    return "keep" if translated(permute(source, order), permute(target, order)) else "outside orbit"


def restrict(ref, candidates, scores, order):
    reason = None
    if not ref:
        reason = "no unique reference"
    elif not all(candidates.values()):
        reason = "unknown candidate"
    labels = {i: reason or keep(ref, candidates[i], order) for i in ALPHABET}
    accepted = [i for i in ALPHABET if labels[i] == "keep"]
    return rank(scores, accepted), accepted, labels


def predict(visible, index):
    suffix, scores, names, ref = geometry(visible, index)
    base = index[()][0]
    candidates = {i: state(tuple(visible)+(i,)) for i in ALPHABET}
    reference = state(ref) if ref else None
    top, survivors, labels = restrict(reference, candidates, scores, ORDER)
    return dict(visible=visible, local=rank(base), linked=rank(scores), ash=top,
                local_counts=[base[i] for i in ALPHABET], linked_counts=[scores[i] for i in ALPHABET],
                suffix=suffix, matching_drawings=len(names), reference=ref, reference_word=reference,
                candidate_words=list(candidates.values()), survivors=survivors,
                decisions=list(labels.values()), abstain=not top)


def forecast():
    verify(25)
    for p, expected in read("forecast-inputs.json").items():
        if digest(ROOT/p) != expected:
            raise ValueError(f"changed forecast input {p}")
    data = read("masked.json")
    dev = data["development"]
    index = windows(dev)
    if set(data) != {"development", "packets"} or not dev:
        raise ValueError("unexpected mask schema")
    packets = []
    for v in data["packets"]:
        if len(v) != 3 or v[0] <= 0:
            raise ValueError("noncanonical visible packet")
        row = predict(v, index)
        # Replaying orientation and reflection through the reference edge must
        # preserve the normalized word. A path endpoint fixes traversal.
        g = Graph(tuple(pairwise(chain(v))))
        for name, h in variants(g):
            ds = [vector(*r) for r in h.runs]
            turns = [angle(a, b) for a, b in pairwise(ds)]
            if turns[0][1] < 0:
                turns = [(a, -b) for a, b in turns]
            if turns != [PAIRS[i] for i in v]:
                raise ValueError(f"changed visible packet under {name}")
        packets.append(row)
    return dict(alphabet=ALPHABET, controls=controls(), packets=packets)


def relabel(forecasts, order):
    for row in forecasts["packets"]:
        words = dict(zip(ALPHABET, row["candidate_words"], strict=True))
        scores = dict(zip(ALPHABET, row["linked_counts"], strict=True))
        yield restrict(row["reference_word"], words, scores, order)[0]
