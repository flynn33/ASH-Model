"""Exact connected-edge trials on the registered two- and three-column diagrams."""
import argparse
import csv
from dataclasses import dataclass
from hashlib import sha256
from io import StringIO
from itertools import combinations, permutations, product
import json
from pathlib import Path

from .arg07 import project

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs/ash-runic-geometry"
BASE = DOCS / "studies/ARG-18"
COLUMNS = ((2, 0), (0, 2), (2, 2))
SHIFTS = ((0, 0), (7, -3))
BUDGET = 256
FROZEN = {
    DOCS/"plans/ARG-18.md": "8b2b8fda1db5271e15fa61f3bf0ff6b2695cdf6d9e9d3ad8c05be8f96aa55525",
    DOCS/"baseline.json": "e3c091f2d1cbe706e95ac59eeb5998b688da101a2f61a422ea07065727adef05",
    DOCS/"studies/controls/fits.json": "d55620f8733d2e95d55ed580fdce70a320aa0f78d72e3aba52817b64f4fb2958",
    BASE/"protocol.md": "7da65eb0a23daff61ec21a7a5e713f74381cf91042a47eed0a206b94e3e00f9d",
}


@dataclass(frozen=True)
class Diagram:
    name: str
    dimension: int
    edges: tuple
    points: tuple
    fixed: str | None


CYCLE = ((0, 1), (1, 2), (2, 3), (3, 0))
DIAGRAMS = (
    Diagram("cycle", 2, CYCLE, ((0, 0), (2, 0), (2, 2), (0, 2)), "abAB"),
    Diagram("repeat", 2, CYCLE[:3], ((0, 0), (2, 0), (2, 2), (4, 2)), "aba"),
    Diagram("diamond", 2, ((0, 1), (1, 2), (0, 3), (3, 2)),
            ((0, 0), (2, 0), (2, 2), (0, 2)), "abba"),
    Diagram("coincident", 3, ((0, 1), (1, 2), (0, 3)),
            ((0, 0), (2, 0), (2, 2), (2, 2)), "abc"),
    Diagram("merged", 3, ((0, 1), (1, 2), (0, 2)), ((0, 0), (2, 0), (2, 2)), "abc"),
    Diagram("tie", 2, ((0, 1),), ((0, 0), (1, 1)), None),
)


def add(p, q):
    return p[0]+q[0], p[1]+q[1]


class Dictionary:
    """One fixed calibration. Preserve coincident vertices under different labels."""

    def __init__(self, d):
        if type(d) is not int or d not in (2, 3):
            raise ValueError("unregistered dimension")
        self.keys = "abc"[:d]
        self.signs = self.keys+self.keys.upper()
        columns = COLUMNS[:d]
        self.fit = {"matrix": tuple(zip(*columns))}
        self.steps = dict(zip(self.keys, columns))
        self.steps.update({k.upper(): (-x, -y) for k, (x, y) in zip(self.keys, columns)})
        self.subsets = {}
        for size in range(d+1):
            for subset in combinations(self.keys, size):
                self.subsets[frozenset(subset)] = (
                    sum(self.steps[k][0] for k in subset),
                    sum(self.steps[k][1] for k in subset),
                )

    def bit(self, source, key):
        mask = 1 << (len(self.keys)-1-self.keys.index(key.lower()))
        if bool(source & mask) != key.isupper():
            return None
        return source ^ mask

    def subset(self, source, key):
        element = {key.lower()}
        target = source - element if key.isupper() else source | element
        return target if target != source else None

    def encode(self, subset):
        return "".join("1" if k in subset else "0" for k in self.keys)

    def method(self, name):
        if name == "cube":
            return (0, self.bit, lambda x: project(self.fit, x),
                    lambda x: format(x, f"0{len(self.keys)}b"))
        if name == "subset":
            return frozenset(), self.subset, self.subsets.__getitem__, self.encode
        if name == "free":
            return (0, 0), lambda p, k: add(p, self.steps[k]), lambda p: p, None
        raise ValueError("unknown model")


def trace(chart, model, edges, word, shift):
    """Reusing a vertex ID requires the exact same model state on every route."""
    start, move, locate, label = chart.method(model)
    if len(word) != len(edges) or not edges or set(word) - set(chart.signs):
        raise ValueError("expected one signed column per edge")
    nodes = [start]
    for (u, v), key in zip(edges, word, strict=True):
        if not (0 <= u < len(nodes) and 0 <= v <= len(nodes)):
            raise ValueError("edges must introduce vertices in rooted order")
        target = move(nodes[u], key)
        if target is None or (v < len(nodes) and nodes[v] != target):
            return None
        if v == len(nodes):
            nodes.append(target)
        if label and move(target, key.swapcase()) != nodes[u]:
            raise ValueError("edge failed its inverse check")
    points = tuple(add(shift, locate(x)) for x in nodes)
    labels = tuple(label(x) for x in nodes) if label else ()
    return points, labels


def search(case, model, *, fixed=False, shift=(0, 0), budget=BUDGET):
    """One trial per signed word. A partial search cannot certify an optimum."""
    if type(budget) is not int or budget < 0:
        raise ValueError("invalid trial budget")
    chart = Dictionary(case.dimension)
    if fixed and not case.fixed:
        raise ValueError("unlabelled diagram")
    words = [case.fixed] if fixed else map("".join, product(chart.signs, repeat=len(case.edges)))
    target = tuple(add(shift, point) for point in case.points)
    feasible, trials = {}, 0
    for word in words:
        if trials == budget:
            return trials, None
        trials += 1
        answer = trace(chart, model, case.edges, word, shift)
        if answer is not None:
            points, labels = answer
            loss = sum((x-u)**2+(y-v)**2 for (x, y), (u, v) in zip(points, target, strict=True))
            feasible[word] = (loss, points, labels)
    return trials, feasible


def compare(case, fixed, shift):
    results = {}
    for method in ("cube", "subset", "free"):
        trials, fits = search(case, method, fixed=fixed, shift=shift)
        if fits is None:
            raise ValueError("registered search exceeded its budget")
        if not fixed:
            short = search(case, method, shift=shift, budget=trials-1)
            if short != (trials-1, None):
                raise ValueError("incomplete search returned a decision")
        results[method] = (trials, fits)
    if results["cube"] != results["subset"]:
        raise ValueError("binary assignment disagreement")
    plane = results["free"][1]
    for word, (loss, points, _) in results["cube"][1].items():
        if plane.get(word) != (loss, points, ()):
            raise ValueError("free model lost a legal path")
    return results


def completions():
    """Enumerate admissible final signed steps with no hidden answer."""
    rows = []
    for d in (2, 3):
        chart = Dictionary(d)
        for first, second in permutations(chart.keys, 2):
            prefix = first+second
            row = dict(d=d, prefix=prefix)
            for model in ("cube", "subset", "free"):
                row[model] = "".join(k for k in chart.signs
                                     if trace(chart, model, CYCLE[:3], prefix+k, SHIFTS[0]))
            if row["cube"] != row["subset"] or not set(row["cube"]) <= set(row["free"]):
                raise ValueError("completion mismatch")
            row["removed"] = "".join(k for k in row["free"] if k not in row["cube"])
            rows.append(row)
    return rows


def dump(data):
    return (json.dumps(data, sort_keys=True, indent=2)+"\n").encode()


def outputs():
    """Retain minimum ties in full and a digest over every feasible assignment."""
    for path, expected in FROZEN.items():
        if sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f"registered input differs: {path.name}")
    diagrams, rows = {}, []
    for case in DIAGRAMS:
        runs = {}
        diagrams[case.name] = dict(columns=COLUMNS[:case.dimension], vertices=case.points,
                                   edges=case.edges, fixed=case.fixed, runs=runs)
        for fixed in ([True, False] if case.fixed else [False]):
            mode = "fixed" if fixed else "unlabelled"
            summary = runs[mode] = {}
            for placement, shift in enumerate(SHIFTS):
                for method, (trials, fits) in compare(case, fixed, shift).items():
                    best = min((f[0] for f in fits.values()), default=None)
                    winners = [word for word, f in fits.items() if f[0] == best]
                    status = "infeasible" if best is None else ("positive" if best else "exact")
                    result = dict(status=status, trials=trials, feasible=len(fits),
                                  loss=best, ties=winners)
                    if placement:
                        original = summary[method]
                        if any(original[k] != v for k, v in result.items()):
                            raise ValueError("translated result differs")
                    else:
                        summary[method] = result
                        result["feasible_sha256"] = []
                        if not fixed:
                            result["exhausted_at"] = trials-1
                    summary[method]["feasible_sha256"].append(sha256(dump(fits)).hexdigest())
                    for word in winners:
                        _, points, labels = fits[word]
                        rows.append(dict(case=case.name, mode=mode, placement=placement,
                                         model=method, word=word, loss=best,
                                         labels=" ".join(labels),
                                         points=" ".join(f"{x}:{y}" for x, y in points)))
    out = StringIO()
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    paths = dict(scope="constructed controls only", budget=BUDGET, translations=SHIFTS,
                 diagrams=diagrams, completions=completions())
    return {"paths.json": dump(paths), "assignments.csv": out.getvalue().encode()}


def check(folder=BASE):
    for name, content in outputs().items():
        if (folder/name).read_bytes() != content:
            raise ValueError(f"output differs: {name}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--check", action="store_true")
    group.add_argument("--rebuild", type=Path, metavar="NEW_DIRECTORY")
    args = parser.parse_args()
    if args.check:
        check()
        print("Verified ARG-18 inputs, assignments and connected path controls")
    else:
        rebuilt = outputs()
        args.rebuild.mkdir(exist_ok=False)
        for name, content in rebuilt.items():
            (args.rebuild/name).write_bytes(content)
        print("Rebuilt", len(rebuilt), "tables in", args.rebuild)
