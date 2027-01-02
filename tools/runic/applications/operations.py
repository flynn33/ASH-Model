"""ARG-26 A/B. Measure physical edits before comparing them with ASH codewords."""
import csv
import json
from collections import Counter
from itertools import combinations, pairwise, product
from math import comb

from ash_model import code
from ..angles.sectors import vector
from ..geometry.arg21 import transform
from ..geometry.arg24 import feature
from ..geometry.release import STUDIES, table
from .common import contact_bit, determinant, graph, intersection

REGISTER = STUDIES.parent / "register" / "v1"
SLOPES = range(-2, 3)
MAPS = {
    "rotate": lambda x, y: (-y, x),
    "reflect": lambda x, y: (-x, y),
    "stretch": lambda x, y: (2*x, y),
    "shear": lambda x, y: (x+y, y),
}
MESSAGES = {"".join(map(str, mask)): "".join(map(str, message))
            for message, mask in code.MESSAGE_CODEWORD_PAIRS}


def fixtures():
    for a, b, c in product(SLOPES, repeat=3):
        if a != b and b != c:
            yield "chain", list(pairwise([(0, 0), (1, a), (2, a+b), (3, a+b+c)]))
    for a in SLOPES:
        yield "cross", [((0, -3), (0, 3)), ((-1, -a), (1, a))]
    for a, b in product(SLOPES, repeat=2):
        yield "staff", [((0, -1), (0, 7)), ((0, 0), (1, a)), ((0, 6), (1, 6+b))]
    for a, b, c in product(SLOPES, repeat=3):
        yield "three", [((0, 0), (1, a)), ((6, 0), (7, b)), ((3, 5), (4, 5+c))]


def sources():
    drawings = json.loads((REGISTER / "drawings.json").read_bytes())
    for i in range(1, 26):
        key = f"I{i:02d}"
        yield key, "register", drawings[key]["name"], drawings[key]["coordinates"]
    for i, (family, lines) in enumerate(fixtures(), 1):
        yield f"F{i:03d}", family, "", lines


def links(g):
    """Test straight tip pairs, keeping exclusions and every permitted addition."""
    lines = [(r[0], r[-1]) for r in g.runs]
    tips = sorted(p for p in g.rays if len(g.rays[p]) == 1)
    for a, b in combinations(tips, 2):
        segment = (a, b)
        if any(not determinant(vector(a, b), vector(p, next(iter(g.rays[p]))))
               for p in segment):
            yield segment, "collinear at tip"
            continue
        try:
            extra = any(intersection(segment, run) not in (None, a, b) for run in lines)
        except ValueError:
            yield segment, "overlap"
            continue
        yield segment, "extra contact" if extra else ""


def classify(before, after):
    mask = f"{int(before, 2) ^ int(after, 2):09b}"
    message = MESSAGES.get(mask, "")
    status = "unchanged" if message == "0000" else "nonzero" if message else "outside"
    return mask, message, status


def trials(key, rule, g, before):
    def row(action, result, segment=(), reason=""):
        after = feature(result) if result else ""
        mask, message, status = classify(before, after) if result else ("", "", "excluded")
        return dict(source=key, rule=rule, operation=action,
                    tips=" ".join(f"{x},{y}" for x, y in segment), before=before,
                    after=after, difference=mask, message=message, status=status, reason=reason)

    for action, fn in MAPS.items():
        yield row(action, transform(g, fn))
    lines = [(r[0], r[-1]) for r in g.runs]
    yield row("switch", graph(lines, rule != "through"))
    for segment, reason in links(g):
        result = None if reason else graph([*lines, segment], rule == "through")
        yield row("connect", result, segment, reason)


def state_counts(rows):
    result = {}
    for label, fields in [("state", ("state",)), ("plus_contact", ("state", "contact")),
                          ("plus_count", ("state", "run_parity"))]:
        bins = Counter(tuple(r[k] for k in fields) for r in rows)
        result[label] = dict(distinct=len(bins), paired=sum(comb(n, 2) for n in bins.values()),
                             largest=max(bins.values()))
    return result


def action_counts(rows):
    counts = {}
    for op in [*MAPS, "switch", "connect"]:
        selected = [r for r in rows if r["operation"] == op]
        status = Counter(r["status"] for r in selected)
        counts[op] = dict(status=dict(status), exclusions=dict(Counter(
            r["reason"] for r in selected if r["reason"])), differences=dict(Counter(
                r["difference"] for r in selected if r["difference"])))
    return counts


def run():
    with (REGISTER / "occurrences.csv").open(encoding="utf8", newline="") as stream:
        fixed = {(r["rule"], int(r["input_no"])): r["input_word"]
                 for r in csv.DictReader(stream) if r["translation_no"] == "0"}
    catalog, states, edits, collisions = {}, [], [], []
    for key, family, name, lines in sources():
        catalog[key] = dict(family=family, name=name, coordinates=lines)
        for rule in ("through", "joined"):
            g = graph(lines, rule == "through")
            word, bit = feature(g), contact_bit(g)
            if family == "register" and fixed[rule, int(key[1:])] != word:
                raise ValueError(f"changed register input {key} / {rule}")
            # Exercise exact rotation, translation, scaling, reflection and serialization order.
            moved = [[(3*x+4*y+9, 4*x-3*y-7) for x, y in reversed(line)]
                     for line in reversed(lines)]
            other = graph(moved, rule == "through")
            if (feature(other), contact_bit(other)) != (word, bit):
                raise ValueError(f"changed under a similarity {key} / {rule}")
            states.append(dict(source=key, family=family, name=name, rule=rule, state=word,
                               contact=bit, run_parity=len(g.runs) % 2))
            edits.extend(trials(key, rule, g, word))

    summary = {}
    for rule in ("through", "joined"):
        summary[rule] = {}
        for family in ("register", "synthetic", "chain", "cross", "staff", "three"):
            cases = [r for r in states if r["rule"] == rule and
                     (r["family"] != "register" if family == "synthetic" else r["family"] == family)]
            ids = {c["source"] for c in cases}
            group = [r for r in edits if r["rule"] == rule and r["source"] in ids]
            summary[rule][family] = dict(sources=len(ids), states=state_counts(cases),
                                         operations=action_counts(group))
            if family == "register":
                for a, b in combinations(cases, 2):
                    if a["state"] == b["state"]:
                        collisions.append(dict(rule=rule, a=a["name"], b=b["name"], state=a["state"],
                                               contact_separates=a["contact"] != b["contact"],
                                               count_separates=a["run_parity"] != b["run_parity"]))
    return {"operations.csv": table(edits), "states.csv": table(states),
            "collisions.csv": table(collisions),
            "operations-sources.json": json.dumps(catalog, sort_keys=True, ensure_ascii=False) + "\n",
            "operations-summary.json": json.dumps(summary, sort_keys=True, indent=2) + "\n"}
