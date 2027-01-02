"""ARG-26 D. Compare structural lookups on finite, ordered contact diagrams."""
from array import array
from collections import Counter
from dataclasses import dataclass
from itertools import combinations, product
import json
from time import perf_counter

from ash_model.bits import bits_to_int
from ash_model.code import CODEWORDS
from ..geometry.arg24 import feature
from ..geometry.release import table
from .common import contact_bit, graph


def patterns():
    """One query per reversal class. Every fifth in each size is absent."""
    for size in range(3, 10):
        words = ("".join(s) for s in product("TX", repeat=size) if s <= s[::-1])
        for i, word in enumerate(words, 1):
            yield word, size < 9 and i % 5 != 0


def segments(word, style):
    """Horizontal spine, contacts four units apart. Query traverses in reverse."""
    lines = [((0, 0), (4 * (len(word) + 1), 0))]
    for i, role in enumerate(word[::-1] if style == "query" else word, 1):
        x = 4 * i
        dx = {"vertical": 0, "oblique": 1, "query": -(i % 2)}[style]
        start = (x, 0) if role == "T" else (x - dx, -2)
        lines.append((start, (x + dx, 2)))
    return lines


def incidence(g):
    """Exact verifier for this family, independent of the degree-based index keys."""
    spine = max(g.runs, key=len)
    contacts = spine[1:-1]
    if len(contacts) < 3 or len(g.runs) != len(contacts) + 1:
        raise ValueError("expected a spine with one tooth per interior contact")
    roles = {}
    for run in g.runs:
        if run == spine:
            continue
        shared = set(run).intersection(contacts)
        if len(shared) != 1 or len(run) not in (2, 3):
            raise ValueError("each tooth must meet the spine exactly once")
        p = shared.pop()
        if p in roles or any(len(g.rays[q]) != 1 for q in run if q != p):
            raise ValueError("unexpected tooth junction")
        if len(run) == 3 and p != run[1]:
            raise ValueError("unexpected interior tooth vertex")
        roles[p] = "T" if len(run) == 2 else ("F" if p in g.free else "J")
    signature = "".join(roles[p] for p in contacts)
    return min(signature, signature[::-1])


def ordered_key(g):
    """Prepend one to distinguish lengths, then encode degrees 3 and 4 as 0 and 1."""
    digits = "".join(str(len(g.rays[p]) - 3) for p in max(g.runs, key=len)[1:-1])
    return int("1" + min(digits, digits[::-1]), 2)


def orbit_ids():
    masks = [bits_to_int(c) for c in CODEWORDS]
    reps = {w: min(w ^ c for c in masks) for w in range(512) if w.bit_count() % 2 == 0}
    dense = {r: i for i, r in enumerate(sorted(set(reps.values())))}
    return {w: dense[r] for w, r in reps.items()}


# Parity is determined. Flipping two of nine positions includes single payload
# flips accompanied by a parity flip. Each legal neighbor has its own bucket.
RADIUS_TWO = (0,) + tuple(((1 << i) | (1 << j)) >> 1 for i, j in combinations(range(9), 2))


@dataclass(frozen=True)
class Record:
    pattern: str
    style: str
    signature: str
    payload: int
    orbit: int
    bit: int
    ordered: int


@dataclass(frozen=True)
class Method:
    name: str
    field: str
    width: int
    extra: bool = False
    neighbors: tuple = (0,)

    def key(self, record, mask=0):
        base = (getattr(record, self.field) ^ mask) & ((1 << self.width) - 1)
        return 2 * base + record.bit if self.extra else base

    @property
    def buckets(self):
        return 1 << (self.width + self.extra)


METHODS = (
    Method("scan", "", 0), Method("B", "bit", 1),
    Method("feature", "payload", 8), Method("feature+B", "payload", 8, True),
    Method("hamming", "payload", 8, False, RADIUS_TWO),
    Method("hamming+B", "payload", 8, True, RADIUS_TWO),
    Method("orbit", "orbit", 4), Method("orbit+B", "orbit", 4, True),
    Method("roles4", "ordered", 4), Method("roles4+B", "ordered", 4, True),
    Method("roles5", "ordered", 5), Method("roles8", "ordered", 8),
    Method("roles8+B", "ordered", 8, True), Method("roles9", "ordered", 9),
)


class Index:
    """Equal direct-address allowance. The scan needs no index."""
    def __init__(self, method, records):
        self.method = method
        self.records = records
        self.offsets = array("H")
        self.ids = array("H")
        if not method.field:
            return
        buckets = [[] for _ in range(512)]
        for i, record in enumerate(records):
            buckets[method.key(record)].append(i)
        for bucket in buckets:
            self.offsets.append(len(self.ids))
            self.ids.extend(bucket)
        self.offsets.append(len(self.ids))
        if self.ids.itemsize != 2:
            raise ValueError("expected a 16-bit unsigned short")

    def lookup(self, query):
        if not self.method.field:
            candidates = range(len(self.records))
            probes = 0
        else:
            candidates = []
            for mask in self.method.neighbors:
                k = self.method.key(query, mask)
                candidates.extend(self.ids[self.offsets[k]:self.offsets[k + 1]])
            probes = len(self.method.neighbors)
        found = {i for i in candidates if self.records[i].signature == query.signature}
        return found, probes, len(candidates)

    def sizes(self):
        # Common record data, graph descriptors and code constants are excluded.
        fixed = 2 * (len(self.ids) + len(self.offsets))
        packed = 2 * (len(self.ids) + self.method.buckets + 1) if fixed else 0
        return dict(index_bytes=fixed, packed_bytes=packed)


def dataset(through, times):
    orbits = orbit_ids()
    records, queries, expected = [], [], {}
    for word, present in patterns():
        expected[word] = set()
        for style in (("vertical", "oblique", "query") if present else ("query",)):
            t0 = perf_counter()
            g = graph(segments(word, style), through)
            t1 = perf_counter()
            signature = incidence(g)
            t2 = perf_counter()
            state = int(feature(g), 2)
            t3 = perf_counter()
            bit = contact_bit(g)
            t4 = perf_counter()
            ordered = ordered_key(g)
            t5 = perf_counter()
            times.update(graph=t1-t0, verify_signature=t2-t1, features=t3-t2,
                         contact_bit=t4-t3, ordered_roles=t5-t4)
            item = Record(word, style, signature, state >> 1, orbits[state], bit, ordered)
            if style == "query":
                queries.append(item)
            else:
                expected[word].add(len(records))
                records.append(item)
    return records, queries, expected


def ids(matches):
    return " ".join(map(str, sorted(matches)))


def evaluate(index, queries, expected, rule, rows):
    totals = Counter()
    for query in queries:
        truth = expected[query.pattern]
        hits, probes, inspected = index.lookup(query)
        if index.method.name == "scan" and hits != truth:
            raise ValueError(f"incidence failed generator truth for {query.pattern}")
        missed, false = len(truth - hits), len(hits - truth)
        rows.append(dict(rule=rule, method=index.method.name, pattern=query.pattern,
                         expected=ids(truth), returned=ids(hits), probes=probes,
                         inspected=inspected, missed=missed, false=false))
        totals.update(probes=probes, inspected=inspected, work=probes + inspected,
                      missed_ids=missed, false_ids=false, exact_queries=hits == truth,
                      multi_candidate=inspected > 1, multi_return=len(hits) > 1,
                      unsupported_nonempty=not truth and bool(hits))
    return {**index.sizes(), **totals}


def run(timings=None):
    rows, inventory, summary = [], [], {}
    for rule in ("through", "joined"):
        times = Counter()
        records, queries, expected = dataset(rule == "through", times)
        if timings is not None:
            timings[rule] = dict(times)
        for items in (records, queries):
            for i, item in enumerate(items):
                inventory.append(dict(rule=rule, id=i if item.style != "query" else "",
                                      **vars(item)))
        methods = {m.name: evaluate(Index(m, records), queries, expected, rule, rows)
                   for m in METHODS}
        summary[rule] = dict(records=len(records), queries=len(queries),
                             unsupported=sum(not s for s in expected.values()),
                             targets=sum(map(len, expected.values())), methods=methods)
    return {"retrieval-queries.csv": table(rows), "retrieval-inventory.csv": table(inventory),
            "retrieval-summary.json": json.dumps(summary, indent=2, sort_keys=True) + "\n"}
