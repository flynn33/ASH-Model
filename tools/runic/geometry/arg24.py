"""Fixed geometry predicates first. Only the second stage loads ASH arithmetic."""
from collections import Counter, defaultdict
import csv
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations, pairwise, permutations, product
import json

from ..angles.controls import INNER
from ..angles.sectors import angle, sectors, vector
from .arg21 import drawings, variants
from .arg23 import placements
from .release import STUDIES, cli, encode, table, verify

PREDICATES = ("acute bend", "obtuse bend", "perpendicular rays", "three rays with continuation",
              "three or more rays with reflex sector", "two opposite pairs",
              "distinct parallel lines", "cycle")
ORDER = tuple(range(7))
STUDY = STUDIES / "ARG-24"


def cycle_exists(g):
    # A free intersection has one vertex per incident run in the path graph.
    parent = {}

    def root(p):
        while parent.setdefault(p, p) != p:
            p = parent[p]
        return p

    for i, run in enumerate(g.runs):
        for a, b in pairwise(run):
            x, y = (root((p, i if p in g.free else None)) for p in (a, b))
            if x == y:
                return True
            parent[x] = y
    return False


def word(bits):
    if len(bits) != 8 or not set(bits) <= {0, 1}:
        raise ValueError("eight predicates required")
    return "".join(str(int(b)) for b in bits) + str(sum(bits) % 2)


def feature(g):
    if g is None:
        return None
    flags = [False]*8
    for p, rays in g.rays.items():
        pairs = [angle(u, v) for u, v in combinations(rays.values(), 2)]
        straight = pairs.count((-1, 0))
        if len(rays) == 2 and p not in g.free:
            d, s = pairs[0]
            flags[0] |= d > 0
            flags[1] |= d < 0 and s != 0
        flags[2] |= any(d == 0 for d, s in pairs)
        flags[3] |= len(rays) == 3 and straight == 1
        flags[4] |= len(rays) >= 3 and any(s < 0 for d, s in sectors(rays)[1])
        flags[5] |= straight >= 2
    for r, t in combinations(g.runs, 2):
        u, v = vector(r[0], r[-1]), vector(t[0], t[-1])
        if angle(u, v)[1] == 0 and r[0] != t[0] and angle(u, vector(r[0], t[0]))[1]:
            flags[6] = True
    flags[7] = cycle_exists(g)
    return word(flags)


def audit():
    verify(24)
    grouped = defaultdict(set)
    rows = []
    alternatives = placements(include_prefixes=True)
    for key, g in drawings().items():
        pos, w = key.split(":")[0][-2:], feature(g)
        grouped[pos].add(w)
        checks = alternatives.get(key, [])
        if g and (not checks or any(feature(h) != w for h in checks) or
                  any(feature(h) != w for _, h in variants(g))):
            raise ValueError("word changed under reconstruction or similarity")
        rows.append(dict(position=pos, assignment=key, word=w, checked_placements=len(checks)))
    resolved = {p: next(iter(ws)) for p, ws in grouped.items() if None not in ws and len(ws) == 1}
    collisions = [(a, b) for a, b in combinations(sorted(resolved), 2) if resolved[a] == resolved[b]]
    meta = dict(predicates=PREDICATES, parity="xor", positions=len(grouped),
                alternatives={k: sorted(x or "unknown" for x in ws) for k, ws in grouped.items()},
                resolved=resolved, distinct=len(set(resolved.values())), collisions=collisions,
                bit_ones=[sum(w[i] == "1" for w in resolved.values()) for i in range(9)])
    return {"feature-map.json": json.dumps(meta, indent=2)+"\n", "states.csv": table(rows)}


def freeze_check():
    for name, content in audit().items():
        if (STUDY / name).read_bytes() != content.encode():
            raise ValueError("feature audit differs from published version")
    return json.loads((STUDY/"feature-map.json").read_bytes())["resolved"]


@lru_cache(maxsize=1)
def arithmetic():
    from ash_model.code import CODEWORDS, syndrome
    masks = {int("".join(map(str, c)), 2) for c in CODEWORDS}
    reps = [min(x ^ c for c in masks) for x in range(512)]
    checks = [syndrome(tuple(map(int, f"{x:09b}"))) for x in range(512)]
    return masks, reps, checks


def translated(x, y):
    masks, reps, checks = arithmetic()
    same = x ^ y in masks
    if same != (reps[x] == reps[y]) or same != (checks[x] == checks[y]):
        raise ValueError("representative, mask and syndrome disagree")
    return same and x != y


def permute(w, order):
    return int("".join(w[i] for i in order)+w[7:], 2)


def controls():
    masks, reps, checks = arithmetic()
    source = int("000110110", 2)
    worked = {}
    for w, wanted in (("101100100", False), ("101100010", True)):
        verdict = translated(source, int(w, 2))
        if verdict != wanted:
            raise ValueError("worked control failed")
        worked[w] = verdict
    # Each subset encodes the presence of inner rays in one fixed external frame.
    stars = {tuple(v for i, v in enumerate(INNER) if b[i]): int(word(b), 2)
             for b in product((0, 1), repeat=8)}
    if len(stars) != 256 or len({reps[x] for x in stars.values()}) != 16:
        raise ValueError("incomplete star inventory")
    for a, b in combinations(stars.values(), 2):
        translated(a, b)
    frames = []
    for swap, sx, sy in product((0, 1), (1, -1), (1, -1)):
        mapping = [INNER.index((sx*v[swap], sy*v[1-swap])) for v in INNER]
        moved = {x: int(word(tuple(int(v in subset) for v in INNER)), 2)
                 for rays, x in stars.items()
                 for subset in [{INNER[mapping[INNER.index(v)]] for v in rays}]}
        preserves = {moved[c] for c in masks} == masks
        if preserves and mapping[7] != 7:
            raise ValueError("invariant coordinate moved")
        frames.append(dict(destination=[i+1 for i in mapping], preserves=preserves,
                           moved_states=sum(x != y for x, y in moved.items())))
    return dict(worked=worked, stars=len(stars), orbits=len({checks[x] for x in stars.values()}),
                frames=frames)


def pairs(resolved):
    with (STUDIES/"ARG-22/recurrences.csv").open(encoding="utf8", newline="") as f:
        data = list(csv.DictReader(f))
    if sorted((r["left"], r["right"]) for r in data) != list(combinations(
            sorted(json.loads((STUDY/"feature-map.json").read_bytes())["alternatives"]), 2)):
        raise ValueError("incomplete pair table")
    for row in data:
        i, j, label = row["left"], row["right"], row["label"]
        a, b = resolved.get(i), resolved.get(j)
        reasons = [] if label in ("positive", "negative") else [label]
        item = dict(left=i, right=j, pattern=label, first=a, second=b, k=None, equal8=None,
                    collision=None, nonzero=None, reason=None)
        if not a or not b:
            reasons.append("unknown word")
        else:
            k = sum(x != y for x, y in zip(a[:7], b[:7], strict=True))
            item.update(k=k, equal8=int(a[7] == b[7]), collision=int(a == b),
                        nonzero=int(translated(int(a, 2), int(b, 2))))
            if a == b:
                reasons.append("collision")
            elif a[7] != b[7]:
                reasons.append("different closure")
            elif k not in (3, 4):
                reasons.append("constant under relabeling")
        item["reason"] = " | ".join(reasons) or "eligible"
        yield item


def comparison(rows):
    groups = defaultdict(lambda: defaultdict(list))
    for i, row in enumerate(rows):
        if row["reason"] == "eligible":
            groups[row["first"][7], row["k"]][row["pattern"]].append(i)
    contrasts = [g for g in groups.values() if len(g) == 2]
    for key in product("01", (3, 4)):
        groups[key]
    masks = arithmetic()[0]
    sets, scores, records = {}, [], []
    counts = Counter()
    for order in permutations(ORDER):
        # The inverse permutation maps canonical lines back to their input labels.
        inverse = tuple(order.index(i) for i in ORDER)
        family = tuple(sorted(permute(f"{x:09b}", inverse) for x in masks if x & 1 and x.bit_count() == 4))
        set_id = sets.setdefault(family, len(sets))
        verdicts = {}
        for i, row in enumerate(rows):
            if row["first"] and row["second"]:
                a, b = (permute(row[key], order) for key in ("first", "second"))
                verdicts[i] = translated(a, b)
                counts[i] += verdicts[i]
        def rate(ids):
            return Q(sum(verdicts[i] for i in ids), len(ids))
        score = (sum(rate(g["positive"])-rate(g["negative"]) for g in contrasts)/len(contrasts)
                 if contrasts else None)
        scores.append(score)
        records.append(dict(order="".join(str(i+1) for i in order), lines=set_id, T=score))
    if len(sets) != 30 or set(Counter(r["lines"] for r in records).values()) != {168}:
        raise ValueError("incorrect relabeling multiplicity")
    for i, row in enumerate(rows):
        row["translated_orders"] = counts.get(i)
        if i in counts and counts[i] != (0 if not row["equal8"] else
                                         {3: 1008, 4: 1008, 7: 5040}.get(row["k"], 0)):
            raise ValueError("incorrect relabeling frequency")
    stat = scores[0]
    detail = dict(sets=len(sets), multiplicity=168,
                  groups={f"{b}/{k}": {label: len(g[label]) for label in ("positive", "negative")}
                          for (b, k), g in groups.items()}, contrast_count=len(contrasts),
                  result="no informative contrast" if stat is None else
                  "no label discrimination" if len(set(scores)) == 1 else "variable",
                  observed=stat, rank=None, upper_tail=None)
    if stat is not None:
        detail.update(rank=1+sum(t > stat for t in scores),
                      upper_tail=Q(sum(t >= stat for t in scores), len(scores)))
    return detail, records


def build():
    resolved = freeze_check()
    rows = list(pairs(resolved))
    detail, records = comparison(rows)
    checks = controls()
    hits = [(r["left"], r["right"]) for r in rows if r["nonzero"]]
    if hits != [("17", "24")] or [r["preserves"] for r in checks["frames"]] != [True]+[False]*7:
        raise ValueError("review descriptive controls")
    if detail["contrast_count"] or Counter(r["pattern"] for r in rows) != {
            "negative": 1, "empty": 22, "unresolved": 5}:
        raise ValueError("unexpected primary relation")
    report = f"""# ARG-24 · Does ASH preserve shared turns?

[Protocol](protocol.md) · [Feature audit](feature-map.json) · [Assignment words](states.csv) · [Position pairs](orbit-pairs.csv) · [All coordinate orders](relabelings.csv) · [Controls](checks.json)

**No informative contrast.** The [recurrence test](../ARG-22/README.md) supplied zero positives. Of 28 pairs, 22 have a confirmed empty member, five are unresolved and only 22–24 qualifies as a negative. Its closure bits differ. No group has both positive and negative cases with the same closure and three or four changed mutable coordinates. The effect, rank and upper-tail fraction are undefined.

### Before orbit scoring

The original predicate order assigns six distinct states to six fully resolved positions. The seven incomplete assignments at 07 and 09 prevent unique states there. Over the six resolved positions, predicates 3, 4 and 7 never fire. A complete version of 07 would share the all-zero word with 11. That conditional coincidence is excluded. The method maps both choices at 24 to the same word even though two additional paths become legal when the crossing is joined.

| Position | Nine-bit state |
|---|---|
""" + "".join(f"| {p} | `{w}` |\n" for p, w in resolved.items()) + f"""
These words survive the [shape witnesses](../ARG-23/README.md) and all registered transformations. Incidence, dot signs, line parallelism, the presence of a reflex gap and closure are invariant under similarities after subdivision removal. A reflection reverses cyclic order and preserves the gap sizes.

### Arithmetic controls

The specified order yields {len(hits)} nonzero translation among 15 resolved pairs, linking 17 to 24. Position 17 has no eligible two-turn path. This descriptive count includes pairs without usable paths. It cannot test the proposed relationship. All 5,040 global orders give 30 distinct line sets with 168 orders each. The blank statistic column records the missing contrast. Each comparison agrees under minimum representatives, XOR membership and syndrome equality.

The separate star occupancy map covers 256 states in 16 admissible orbits. Only the identity preserves the code among the eight square frames. Position in the frame matters for this diagnostic map. The two worked controls reproduce the expected negative and positive outcomes. No projection is used and no dimensional preference follows.

Replay with `python3.12 -m tools.runic.geometry.arg24 --check` from repository root with the source package installed or `PYTHONPATH=src`. Use `--rebuild NEW_DIRECTORY` to regenerate. The prediction comparison remains exploratory.
"""
    return {**audit(), "orbit-pairs.csv": table(rows), "relabelings.csv": table(records),
            "checks.json": encode(dict(controls=checks, comparison=detail, translations=hits)),
            "limitations.md": report}


if __name__ == "__main__":
    cli(24, build)
