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


def scores(locked, answers):
    """One row per family and method. Frozen packets can represent several endings."""
    predictions = {tuple(row["visible"]): row for row in locked["packets"]}
    counts = Counter()
    rows, results = [], []
    for sample in answers["rows"]:
        v, y, family = tuple(sample["visible"]), sample["turn"], sample["family"]
        record = predictions[v]
        counts[family, v, y] += 1
        item = dict(family=family, visible=encode(v).strip(), answer=y)
        for method in METHODS:
            top = record[method]
            legal = record["survivors"] if method == "ash" else ALPHABET
            item.update({method: int(top == [y]), method+"_top": len(top),
                         method+"_covers": int(y in top), method+"_kept": len(legal),
                         method+"_retains": int(y in legal)})
        item["filter_removed_truth"] = int(bool(record["reference"]) and y not in record["survivors"])
        rows.append(item)
    if set(predictions) != {v for family, v, turn in counts}:
        raise ValueError("answer coverage")
    for f in FAMILIES:
        group = [r for r in rows if r["family"] == f]
        ceiling = sum(max(counts[f, v, t] for t in ALPHABET) for v in predictions)
        for i, m in enumerate(METHODS):
            prev = METHODS[i-1] if i else None
            def total(name):
                return sum(r[m+name] for r in group)
            n = len(group)
            change = Counter(r[m]-r[prev] for r in group) if prev else {}
            results.append(dict(family=f, method=m, cases=n, unique_hits=total(""),
                                rate=Q(total(""), n), best_for_packet=ceiling,
                                covered=sum(r[m+"_top"] > 0 for r in group),
                                unique=sum(r[m+"_top"] == 1 for r in group),
                                top_contains_truth=total("_covers"), mean_top_size=Q(total("_top"), n),
                                mean_survivors=Q(total("_kept"), n), truth_retained=total("_retains"),
                                removed_by_filter=sum(r["filter_removed_truth"] for r in group)
                                if m == "ash" else 0, previous=prev,
                                gains=change[1] if prev else None, losses=change[-1] if prev else None,
                                unchanged=change[0] if prev else None))
    return rows, results


def permutation_trials(locked, answers):
    # A packet has a single forecast even when the key has several completions.
    by_packet = defaultdict(Counter)
    for row in answers["rows"]:
        by_packet[tuple(row["visible"]), row["turn"]][row["family"]] += 1
    hits, rows = [], []
    for order in permutations(ORDER):
        unique, hit = 0, Counter()
        for packet, top in zip(locked["packets"], relabel(locked, order), strict=True):
            if len(top) == 1:
                unique += 1
                hit.update(by_packet[tuple(packet["visible"]), top[0]])
        hits.append(tuple(hit[f] for f in FAMILIES))
        rows.append(dict(order="".join(str(i+1) for i in order), unique_packets=unique,
                         **{f: hit[f] for f in FAMILIES}))
    return hits, table(rows)


def summary(answers, results, hits):
    sizes = [sum(r["family"] == f for r in answers["rows"]) for f in FAMILIES]
    rates = {m: sum(row["rate"] for row in results if row["method"] == m)/3 for m in METHODS}
    family_hit = tuple(row["unique_hits"] for row in results if row["method"] == "ash")
    if family_hit != hits[0]:
        raise ValueError("canonical row differs")
    pool = [sum(Q(x, n) for x, n in zip(h, sizes, strict=True))/3 for h in hits]
    frequencies = defaultdict(lambda: defaultdict(Q))
    for row in answers["rows"]:
        frequencies[tuple(row["visible"])][row["turn"]] += Q(1, 3*sizes[FAMILIES.index(row["family"])])
    return dict(family_weighted_rates=rates, linked_minus_local=rates["linked"]-rates["local"],
                ash_minus_linked=rates["ash"]-rates["linked"],
                grouped_ceiling=sum(max(freq.values()) for freq in frequencies.values()),
                raw_max_hits=sum(g["best_hits"] for g in answers["groups"]),
                cases=len(answers["rows"]), ambiguous_packets=sum(len(f) > 1 for f in frequencies.values()),
                legal_directions=len(ALPHABET), packets=len(frequencies),
                relabel_scores=Counter(map(str, pool)), at_least_observed=sum(v >= pool[0] for v in pool))


def build():
    from .verify25 import check
    masked, answers, locked = read("masked.json"), read("answers.json"), read("forecasts.json")
    files = replay(answers)
    for name, value in files.items():
        if (STUDY/name).read_bytes() != value.encode():
            raise ValueError("commitment or package mismatch")
    files["forecasts.json"] = json.dumps(forecast(), indent=2, sort_keys=True)+"\n"
    if (STUDY/"forecasts.json").read_bytes() != files["forecasts.json"].encode():
        raise ValueError("forecast lock changed")
    trials, results = scores(locked, answers)
    hits, orders = permutation_trials(locked, answers)
    check(masked, locked, answers, hits)
    overview = summary(answers, results, hits)
    for filename in ("generator.json", "forecast-inputs.json"):
        files[filename] = (STUDY/filename).read_text(encoding="utf8")
    files.update({"scores.csv": table(results), "decisions.csv": table(trials),
                  "orders.csv": orders, "summary.json": encode(overview),
                  "report.md": report(overview, results)})
    return files


def report(overview, results):
    if (overview["cases"], overview["packets"], overview["linked_minus_local"],
            overview["relabel_scores"]) != (61, 21, Q(5, 56), {"0": 5040}):
        raise ValueError("report no longer describes the sealed draw")
    lines = []
    for f in FAMILIES:
        group = [r for r in results if r["family"] == f]
        first = group[0]
        hits = " | ".join(str(row["unique_hits"]) for row in group)
        lines.append(f"| {f} | {first['cases']} | {hits} | {first['best_for_packet']} |")
    return """# ARG-25 · Can a missing direction be predicted?

**The ordered method gave seven unique correct answers in 61 constructed cases. Six were guaranteed once it chose any single direction on six fully balanced sets. The ASH filter abstained throughout.** This challenge provides little evidence that the method generalizes.

[Protocol](protocol.md) · [Masked inputs](masked.json) · [Forecasts](forecasts.json) · [Released key](answers.json) · [Full scores](scores.csv) · [Individual decisions](decisions.csv) · [All 5,040 orders](orders.csv) · [Summary](summary.json)

## How to read the score

Each case hides the last of four turns. Each method can pick one direction, tie or abstain. Only a single correct choice earns a point. The last column gives the largest possible number of correct guesses for a method making one choice per distinct visible input, with perfect knowledge of the frequencies.

| Family | Cases | Local | Ordered | Ordered + ASH | Maximum |
|---|---:|---:|---:|---:|---:|
""" + "\n".join(lines) + """
| **Total** | **61** | **0** | **7** | **0** | **21** |

Weighting families equally gives 0%, 8.93% and 0%. The paired increments are +5/56 and −5/56. The ordered method gains seven, loses zero and leaves 54 unchanged. Adding the filter loses seven and leaves 54 unchanged. The prespecified score improves over the local baseline. It measures the ability to break ties as well as accuracy.

- **Local frequencies** tie on two opposite-sense turns for every case. The answer is in that pair 18 times. All directions have mirror partners of equal frequency because the development counts include whole reflections. A unique local prediction is impossible under this rule.
- **Ordered geometry** chooses one direction on 45 cases, of which seven succeed. Its other 16 cases are ties. Its top set contains the truth 12 times. Of the 13 repeated or reversed sequences, only one is uniquely correct.
- **Independent endings** use eight visible chains with all six completions each. Any method picking one answer on each of those eight chains scores exactly eight of 48. The ordered method picks one on six chains and ties on two. The six hits therefore provide no evidence of a learned preference.
- **ASH** is exploratory because [ARG-24](../ARG-24/limitations.md) has no informative contrast. Twenty of 21 visible chains lack a unique development reference. For the remaining chain, (3, 2, 3), one candidate repeats the reference word and the others differ in just one or two of the first seven bits. The true continuation, 2, is filtered out. No candidate survives any of the 5,040 orders. All score equally. No ASH advantage is established.

All 21 visible packets admit six legal directions. Eight have multiple distinct observed answers. The ceiling with equal family weights is 13/18, compared with 21/61 when weighting individual cases equally. A ceiling computed after unsealing describes ambiguity. It is unavailable to the predictor.

## Controls and replay

The fixed loop at 22 recovers its fourth turn by the full-turn identity. Every one of 625 four-branch prefixes accepts five terminal directions on the independent frame. Both controls stay outside the score. No corrected drawing enters the challenge.

The [generator](generator.json) fixes the finite alphabet, template partition, deduplication and weights. The six signed integers encode turns relative to the incoming segment. Every bend is noncollinear. Fixing the attachment fixes traversal, and the sign of the first turn fixes reflection. A shorter admissible extension keeps its line, angle and incidence. Scaling, translating and rotating preserve all relative angles. A global reflection reverses all signs together. Reversing the edge descriptions or suppressing a straight subdivision preserves the normalized sequence.

The [sealed input commit](https://github.com/flynn33/ASH-Model/commit/a575f0516f31eec807b4fe54e3fd546eaaf8e41e) included the [salted digest](commitment.json). The [forecast commit](https://github.com/flynn33/ASH-Model/commit/1d2c6904e2ee7b807e7ab37665feb0360b49c5a8) preceded key disclosure. An independent machine verifier kept the key. The generator was public, so a recognizable pattern could suggest an ending. Only registered frequency windows, roles and candidate states enter forecasts.

Candidate lists follow the alphabet in the forecasts file. Counts retain all four path actions with multiplicity. Local scores use every turn in the development set. Ordered scores use the longest visible suffix with a following turn in those paths. An empty ASH list means abstention. The decision file distinguishes a missing reference from rejection of the true answer by the filter via the last column. See the forecasts for individual rejection reasons.

With the source package installed or PYTHONPATH set to src, run `python3.12 -m tools.runic.geometry.arg25 --check` or `--rebuild NEW_DIRECTORY`. The replay regenerates the challenge from the released seed and salt, checks the locked predictions byte for byte, and independently recomputes the scores using backward matching and parity equations. A new predictor needs a fresh test set.
"""


if __name__ == "__main__":
    cli(25, build)
