"""ARG-29. Offline retrieval of complete ordered junction patterns."""
from array import array
from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations, permutations, product
import json

from ash_model import bits, code
from ..applications.common import graph
from ..applications.notation import Staff, draw, transformed
from ..applications.retrieval import orbit_ids
from ..geometry.release import table

FAMILIES = ("loop", "fork", "rails")


def canonical(family, word):
    """Generator truth. Enumerate symmetries before constructing the geometry."""
    if family == "loop":
        return min(w[i:] + w[:i] for w in (word, word[::-1]) for i in range(0, 8, 2))
    if family == "fork":
        return min("".join(p) for p in permutations((word[:2], word[2:4], word[4:])))
    if family == "rails":
        return min(x + y for a, b in permutations((word[:4], word[4:]))
                   for x in (a, a[::-1]) for y in (b, b[::-1]))
    raise ValueError("unknown template")


def patterns():
    for family in FAMILIES:
        width = 6 if family == "fork" else 8
        words = (f"{n:0{width}b}" for n in range(1 << width))
        unique = (s for s in words if canonical(family, s) == s)
        for i, word in enumerate(unique, start=1):
            yield family, word, i % 5 != 0


def segments(family, word, style):
    """Add short terminating or crossing teeth, then transform the entire diagram."""
    if family == "loop":
        bases = [(0, 0, 1, 0), (12, 0, 0, 1), (12, 12, -1, 0), (0, 12, 0, -1)]
    elif family == "fork":
        bases = [(0, 0, 0, 1), (0, 0, 1, -1), (0, 0, -1, -1)]
    elif family == "rails":
        bases = [(0, 0, 1, 0), (0, 12, 1, 0)]
    else:
        raise ValueError("unknown template")
    rails = family == "rails"
    distances = (4, 8, 16, 20) if rails else (4, 8)
    span = 24 if rails else 12
    lines = [((12, 0), (12, 12))] if rails else []
    teeth = []
    for x, y, dx, dy in bases:
        lines.append(((x, y), (x + span*dx, y + span*dy)))
        teeth.extend((x + d*dx, y + d*dy, dy, -dx) for d in distances)
    for (x, y, u, v), digit in zip(teeth, word, strict=True):
        lines.append(((x - int(digit)*u, y - int(digit)*v), (x + u, y + v)))
    if style == "plain":
        return lines
    if style == "shear":
        return [[(x+y, y) for x, y in line] for line in lines]
    if style == "query":
        return transformed(lines)
    raise ValueError("unknown pose")


def describe(g):
    """Recover the template and all tooth incidences, independently of generator labels."""
    core = [r for r in g.runs if len(r) >= 4]
    skeleton = {p for r in core for p in r}
    entries = {}
    bridge = []
    for r in g.runs:
        if len(r) >= 4:
            continue
        hits = skeleton.intersection(r)
        if len(hits) == len(r) == 2:
            bridge.append(r)
            continue
        if len(hits) != 1:
            raise ValueError("missing or extra contact")
        p = hits.pop()
        if p in entries or (len(r) == 3 and r[1] != p):
            raise ValueError("invalid tooth")
        if any(len(g.rays[q]) != 1 for q in r if q != p):
            raise ValueError("nonterminal tooth tip")
        entries[p] = "T" if len(r) == 2 else ("F" if p in g.free else "J")

    def role(p):
        if p not in entries:
            raise ValueError("expected tooth")
        return entries[p]

    if len(core) == 4 and not bridge and all(len(r) == 4 for r in core):
        family = "loop"
        if len(entries) != 8:
            raise ValueError("expected eight loop teeth")
        def walk(first):
            remaining = [r for r in core if r != first and r != first[::-1]]
            run = first
            out = []
            while True:
                out.extend(map(role, run[1:-1]))
                if not remaining:
                    break
                neighbors = [r for r in remaining if run[-1] in (r[0], r[-1])]
                if len(neighbors) != 1:
                    raise ValueError("ambiguous corner")
                nxt = neighbors[0]
                remaining.remove(nxt)
                run = nxt if nxt[0] == run[-1] else nxt[::-1]
            if run[-1] != first[0]:
                raise ValueError("open loop")
            return "".join(out)
        readings = [walk(r) for arm in core for r in (arm, arm[::-1])]
    elif len(core) == 3 and not bridge and all(len(r) == 4 for r in core):
        family = "fork"
        common = set.intersection(*({r[0], r[-1]} for r in core))
        if len(common) != 1 or len(entries) != 6:
            raise ValueError("invalid fork")
        root = common.pop()
        arms = [r if r[0] == root else r[::-1] for r in core]
        if len(g.rays[root]) != 3 or any(len(g.rays[r[-1]]) != 1 for r in arms):
            raise ValueError("extra fork edge")
        readings = ["".join(role(p) for r in order for p in r[1:-1])
                    for order in permutations(arms)]
    elif len(core) == 2 and len(bridge) == 1 and all(len(r) == 7 for r in core):
        family = "rails"
        if (set(bridge[0]) != {r[3] for r in core} or len(entries) != 8
                or any(len(g.rays[r[i]]) != d for r in core for i, d in ((0, 1), (3, 3), (-1, 1)))):
            raise ValueError("invalid rail bridge")
        words = ["".join(role(r[i]) for i in (1, 2, 4, 5)) for r in core]
        readings = [x+y for x in (words[0], words[0][::-1]) for y in (words[1], words[1][::-1])]
        readings += [s[4:]+s[:4] for s in readings]
    else:
        raise ValueError("unsupported template")
    # The verifier retains the crossing convention. The address uses one bit per role.
    signature = min(readings)
    digits = min("".join("0" if c == "T" else "1" for c in s) for s in readings)
    return family, signature, int(digits, 2)


@lru_cache(maxsize=256)
def staff_word(value):
    raw = bits.make_integrity_state(bits.int_to_bits(value, length=8))
    read = Staff.parse(transformed(draw(raw))).word
    if read != raw:
        raise ValueError("staff path changed")
    return read


@dataclass(frozen=True)
class Entry:
    uid: str
    family: str
    pattern: str
    style: str
    signature: str
    first: int
    roles: int
    path: tuple


def entry(uid, family, pattern, style, through):
    g = graph(segments(family, pattern, style), through)
    template, signature, roles = describe(g)
    if template != family or roles != int(pattern, 2):
        raise ValueError("generator disagrees with incidence")
    line = max(g.runs, key=len)
    digit = "".join(str(len(g.rays[p])-3) for p in line[1:-1])
    first = int("1" + min(digit, digit[::-1]), 2)
    path = (staff_word(FAMILIES.index(template)), staff_word(roles))
    return Entry(uid, template, pattern, style, signature, first, roles, path)


def corpus(rule):
    records, queries, truth = [], [], {}
    prefix = rule[0].upper()
    for family, word, keep in patterns():
        query = entry(f"{prefix}Q{len(queries):04d}", family, word, "query", rule == "through")
        queries.append(query)
        truth[query.uid] = set()
        if keep:
            for style in ("plain", "shear"):
                record = entry(f"{prefix}R{len(records):04d}", family, word, style, rule == "through")
                records.append(record)
                truth[query.uid].add(record.uid)
    return records, queries, truth


def addresses(rule, records, queries, truth):
    for e in records + queries:
        key = ".".join("".join(map(str, w)) for w in e.path)
        yield dict(kind="query" if e.style == "query" else "record", id=e.uid,
                   family=e.family, key=key, expected=" ".join(sorted(truth.get(e.uid, ()))),
                   rule=rule)


@lru_cache(maxsize=1)
def orbit_table():
    """Rank all sixteen even orbits. The three family tags have distinct orbits."""
    labels = orbit_ids()
    families = {labels[bits.bits_to_int(staff_word(i))]: i for i in range(len(FAMILIES))}
    if len(families) != len(FAMILIES):
        raise ValueError("family tags merged")
    return labels, families


def orbit_address(path):
    labels, families = orbit_table()
    family, word = path
    group = families[labels[bits.bits_to_int(family)]]
    orbit = labels[bits.bits_to_int(word)]
    anchor = code.coset_representative(word)
    residual = code.message_for(bits.xor_bits(anchor, word))
    if code.translate(anchor, code.encode(residual)) != word:
        raise ValueError("residual failed to restore role word")
    return group, orbit, bits.bits_to_int(residual)


# Flatten both levels before a direct-address lookup. High digits distinguish
# the three supported families. All stores contain records from every family.
BUCKETS = {"scan": 0, "first": 64, "ordered8": 256, "truncated": 48, "orbit": 48,
           "ordered": 768, "staff": 768, "orbit_residual": 768}


def keys(e):
    group = FAMILIES.index(e.family)
    first_word, role_word = e.path
    family, orbit, residual = orbit_address(e.path)
    return dict(first=e.first, ordered8=e.roles,
                truncated=16*group + e.roles % 16, orbit=16*family + orbit,
                ordered=256*group + e.roles,
                staff=256*bits.bits_to_int(first_word[:-1]) + bits.bits_to_int(role_word[:-1]),
                orbit_residual=256*family + 16*orbit + residual)


class Index:
    """16-bit cumulative offsets and record slots. Shared source metadata excluded."""
    def __init__(self, records, routes, method):
        self.method = method
        self.records = records
        self.offsets = array("H")
        self.slots = array("H")
        if self.slots.itemsize != 2:
            raise ValueError("expected a 16-bit array")
        if method == "scan":
            return
        buckets = [[] for _ in range(BUCKETS[method])]
        for i, record in enumerate(records):
            buckets[routes[record.uid][method]].append(i)
        for entries in buckets:
            self.offsets.append(len(self.slots))
            self.slots.extend(entries)
        self.offsets.append(len(self.slots))

    def lookup(self, query, route):
        if self.method == "scan":
            slots = range(len(self.records))
            probes = 0
        else:
            k = route[self.method]
            slots = self.slots[self.offsets[k]:self.offsets[k+1]]
            probes = 1
        found = {self.records[i].uid for i in slots if self.records[i].family == query.family
                 and self.records[i].signature == query.signature}
        return found, probes, len(slots)

    def nbytes(self):
        return 2 * (len(self.offsets) + len(self.slots))


def evaluate(index, rule, queries, routes, truth, detail):
    totals = Counter()
    by_family = {family: Counter() for family in FAMILIES}
    for q in queries:
        expected = truth[q.uid]
        found, probes, inspected = index.lookup(q, routes[q.uid])
        if index.method == "scan" and found != expected:
            raise ValueError(f"generator and incidence disagree at {q.uid}")
        missed, false = len(expected-found), len(found-expected)
        detail.append(dict(rule=rule, family=q.family, id=q.uid, method=index.method,
                           expected=" ".join(sorted(expected)), returned=" ".join(sorted(found)),
                           probes=probes, inspected=inspected, missed=missed, false=false))
        for counts in (totals, by_family[q.family]):
            counts.update(queries=1, exact=found == expected, unsupported=not expected,
                          missed_ids=missed, false_ids=false, multiple_candidates=inspected > 1,
                          extra_candidates=inspected > len(found), multiple_returns=len(found) > 1,
                          probes=probes, inspected=inspected, work=probes+inspected)
    return dict(index_bytes=index.nbytes(), buckets=BUCKETS[index.method],
                **totals, by_family=by_family)


def supplementary(rule, records, queries, truth, reference, rows):
    """Post-result sensitivity analysis. Every four-coordinate truncation."""
    comparisons = Counter(cheaper=0, tied=0, dearer=0)
    work = []
    for subset in combinations(range(8), 4):
        routes = {}
        for item in records + queries:
            value = bits.bits_to_int(tuple(item.path[1][i] for i in subset))
            routes[item.uid] = {"truncated": 16*FAMILIES.index(item.family) + value}
        index = Index(records, routes, "truncated")
        results = evaluate(index, rule, queries, routes, truth, [])
        if results["missed_ids"] or results["false_ids"]:
            raise ValueError("supplementary truncation lost a record")
        cost = results["work"]
        work.append(cost)
        relation = "cheaper" if cost < reference else "tied" if cost == reference else "dearer"
        comparisons[relation] += 1
        rows.append(dict(rule=rule, positions=" ".join(str(x+1) for x in subset),
                         work=cost, versus_orbit=relation, inspected=results["inspected"],
                         exact=results["exact"], index_bytes=index.nbytes(),
                         **{family: data["work"] for family, data in results["by_family"].items()}))
    return dict(plain_keys=len(work), best=min(work), worst=max(work), versus_orbit=comparisons,
                orbit_rank_including_self=1+comparisons["cheaper"])


def run():
    address_rows, detail, inventory, summary, extra = [], [], [], {}, []
    for rule in ("through", "joined"):
        records, queries, truth = corpus(rule)
        address_rows.extend(addresses(rule, records, queries, truth))
        routes = {}
        for item in records + queries:
            routes[item.uid] = keys(item)
            inventory.append(dict(rule=rule, id=item.uid, family=item.family,
                                  pattern=item.pattern, style=item.style,
                                  incidence=item.signature, **routes[item.uid]))
        methods = {m: evaluate(Index(records, routes, m), rule, queries, routes, truth, detail)
                   for m in BUCKETS}
        sweep = supplementary(rule, records, queries, truth, methods["orbit"]["work"], extra)
        summary[rule] = dict(records=len(records), queries=len(queries),
                             unsupported=sum(not group for group in truth.values()),
                             targets=sum(map(len, truth.values())),
                             distinct_pattern_min_bits=(len(queries)-1).bit_length(),
                             methods=methods, supplementary=sweep)
    return {"addresses.csv": table(address_rows), "memory-keys.csv": table(inventory),
            "memory-queries.csv": table(detail),
            "memory-supplementary.csv": table(extra),
            "memory-summary.json": json.dumps(summary, indent=2, sort_keys=True) + "\n"}
