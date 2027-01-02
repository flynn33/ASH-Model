"""ARG-31. Exact quotient, ordered signed walks and reversible ASH coordinates."""
from collections import Counter
import csv
from itertools import combinations, product
import json

from ash_model import adinkra, bits, code
from ..applications.common import graph
from ..applications.notation import Staff, draw
from ..geometry.arg24 import feature
from ..geometry.release import STUDIES, table

MESSAGES = tuple(product((0, 1), repeat=4))
STATIONS = tuple(i for i in range(9) if i != code.INVARIANT_COORDINATE)


def binary(word):
    return "".join(map(str, word))


def require(condition, label):
    if not condition:
        raise ValueError(label)


def punctures():
    """Compare all ways of deleting one station, before any quotienting."""
    for i in range(9):
        masks = [c[:i] + c[i+1:] for c in code.CODEWORDS]
        even = sum(bits.parity(c) == 0 for c in masks)
        restored = 0
        for word in product((0, 1), repeat=9):
            shorter = word[:i] + word[i+1:]
            rebuilt = shorter[:i] + (bits.parity(shorter),) + shorter[i:]
            restored += rebuilt == word
            require((rebuilt == word) == bits.is_integrity_valid(word), "puncture inverse")
        # A closed odd walk exists precisely when an odd mask vanishes in the quotient.
        yield dict(station=i+1, distinct_masks=len(set(masks)), distance=code.minimum_distance(masks),
                   even_masks=even, doubly_even=all(sum(c) % 4 == 0 for c in masks),
                   bipartite=even == len(masks), parity_inverse_of_512=restored)


class Projection:
    """Puncture station eight. The residual locates a word inside its vertex."""
    def __init__(self):
        self.vertices = adinkra.quotient_vertices()
        self.lookup = {member: v.identifier for v in self.vertices for member in v.members}

    def split(self, word):
        short = code.puncture_invariant_coordinate(word)
        vertex = self.lookup[short]
        diff = bits.xor_bits(short, self.vertices[vertex].representative)
        return vertex, code.message_for(diff[:7] + (0,) + diff[7:]), word[7]

    def lift(self, vertex, residual, eighth=None):
        v = self.vertices[vertex]
        r = v.representative
        station = v.parity if eighth is None else eighth
        return code.translate(r[:7] + (station,) + r[7:], code.encode(residual))

    def register(self):
        raw = json.loads((STUDIES.parent / "register/v1/drawings.json").read_bytes())
        for rule in ("through", "joined"):
            for i in range(1, 26):
                key = f"I{i:02d}"
                record = raw[key]
                state = tuple(map(int, feature(graph(record["coordinates"], rule == "through"))))
                v, m, station = self.split(state)
                require(Staff.parse(draw(self.lift(v, m))).word == state, "register lift")
                yield dict(rule=rule, source=key, name=record["name"], word=binary(state),
                           vertex=v, residual=binary(m), eighth=station)

    def inventory(self):
        for word in product((0, 1), repeat=9):
            v, m, station = self.split(word)
            valid = bits.is_integrity_valid(word)
            require(self.lift(v, m, station) == word, "raw inverse")
            require((self.lift(v, m) == word) == valid, "valid inverse")
            staff = Staff.parse(draw(word))
            require(staff.word == word, "geometry inverse")
            row = dict(word=binary(word), valid=valid, vertex=v, residual=binary(m), eighth=station)
            for msg in MESSAGES:
                target = code.translate(word, code.encode(msg))
                require(self.split(target) == (v, bits.xor_bits(m, msg), station), "translation")
                if valid:
                    require(Staff.parse(staff.apply(msg)).word == target, "geometric execution")
                row["m" + binary(msg)] = bits.bits_to_int(target)
            yield row

    def edges(self):
        iso = adinkra.quotient_matrix_isomorphism()
        require(iso["valid"], "color isomorphism")
        signs = {(e.boson, e.fermion, e.color): e.sign for e in adinkra.matrix_edges()}
        for a, b, color in adinkra.quotient_edges():
            if self.vertices[a].parity:
                a, b = b, a
            boson = iso["boson_map"][str(a)]
            fermion = iso["fermion_map"][str(b)]
            k = adinkra.QUOTIENT_TO_MATRIX_COLOR[color]
            require(self.vertices[b].parity == 1, "bipartition")
            yield dict(even=a, odd=b, station=STATIONS[color]+1, color=color+1,
                       matrix_color=k+1, boson=boson, fermion=fermion,
                       sign=signs[boson, fermion, k])


def signed_walks(edges):
    next_edge = {}
    for e in edges:
        a, b, k, s = (e[key] for key in ("even", "odd", "color", "sign"))
        next_edge[a, k] = b, s
        next_edge[b, k] = a, s
    require(len(next_edge) == 128, "missing color")

    def walk(start, colors):
        path, sign = [start], 1
        for color in colors:
            target, weight = next_edge[path[-1], color]
            path.append(target)
            sign *= weight
        return path, sign

    squares, rows = set(), []
    for v in range(16):
        for a, b in combinations(range(1, 9), 2):
            path, sign = walk(v, (a, b, a, b))
            require(path[-1] == v and sign == -1 and len(set(path)) == 4, "dashing")
            squares.add((a, b, tuple(sorted(path[:-1]))))
        for msg in MESSAGES:
            mask = code.encode(msg)
            order = [i+1 for i, station in enumerate(STATIONS) if mask[station]]
            path, sign = walk(v, order)
            require(path[-1] == v, "translation must close")
            swap_sign = ""
            if order:
                swapped, swap_sign = walk(v, [order[1], order[0], *order[2:]])
                require(swapped[-1] == v and swap_sign == -sign, "order sensitivity")
            rows.append(dict(vertex=v, message=binary(msg), mask=binary(mask),
                             colors=" ".join(map(str, order)), path=" ".join(map(str, path)),
                             sign=sign, swapped_sign=swap_sign))
    require(len(squares) == 112, "square inventory")
    return rows, len(squares)


def signature_table(projection, walks):
    """Supplementary. Fix ascending order and divide loop signs by signs at vertex zero."""
    signs = {(r["vertex"], r["mask"]): r["sign"] for r in walks}
    for v in projection.vertices:
        r = v.representative
        signature = tuple(int(signs[v.identifier, binary(g)] != signs[0, binary(g)])
                          for g in code.GENERATOR_MATRIX)
        require(signature == tuple(sum(x*y for x, y in zip(r, code.puncture_invariant_coordinate(g)))
                                   % 2 for g in code.GENERATOR_MATRIX), "signed generator checks")
        yield dict(vertex=v.identifier, representative=binary(r), parity=v.parity,
                   relative_sign_bits=binary(signature))


def dimensions(projection, index, edges):
    """Append free bits, with integrity tested only on the original nine stations."""
    base_edges = {(min(r["even"], r["odd"]), max(r["even"], r["odd"]), r["station"])
                  for r in edges}
    inverse = {(v, m, x): bits.bits_to_int(projection.lift(v, m, x))
               for v, m, x in product(range(16), MESSAGES, (0, 1, None))}
    masks = [bits.bits_to_int(code.encode(m)) for m in MESSAGES]
    for n in range(9, 13):
        k = n - 9
        # Full quotient key keeps the eighth station and the new labels.
        full, compact, valid = [], [], 0
        for word in range(1 << n):
            row = index[word >> k]
            tail = word & ((1 << k) - 1)
            v, m, station = row["vertex"], tuple(map(int, row["residual"])), row["eighth"]
            full.append((v, station, tail))
            compact.append(v)
            rebuilt = (inverse[v, m, station] << k) | tail
            inferred = (inverse[v, m, None] << k) | tail
            require(rebuilt == word and (inferred == word) == row["valid"], "extended inverse")
            valid += row["valid"]
        moves = 0
        for word, key in enumerate(full):
            for j, mask in enumerate(masks):
                target = word ^ (mask << k)
                require(full[target] == key and target >> k == index[word >> k][f"m{j:04b}"],
                        "extended translation")
                moves += 1
        quotient, images = set(), Counter()
        collapsed, total = 0, 0
        for word, key in enumerate(full):
            for i in range(n):
                bit = 1 << (n-1-i)
                if word & bit:
                    continue
                other = word | bit
                total += 1
                quotient.add((*sorted((key, full[other])), i+1))
                a, b = sorted((compact[word], compact[other]))
                if a == b:
                    require(i not in STATIONS, "active edge collapsed")
                    collapsed += 1
                else:
                    images[a, b, i+1] += 1
        require(set(images) == base_edges and len(set(images.values())) == 1, "edge image")
        require(len(quotient)*2 == n*len(set(full)), "full quotient edges")
        yield dict(dimension=n, words=len(full), valid=valid, reconstructed=len(full),
                   translations=moves, edges=total, full_vertices=len(set(full)),
                   full_edges=len(quotient), projected_vertices=len(set(compact)),
                   words_per_vertex=len(full)//16, valid_per_vertex=valid//16,
                   collapsed_edges=collapsed, projected_edges=len(images),
                   multiplicity=next(iter(images.values())))


def pair_inventory(register):
    """Supplementary. Classify every unordered pair, including shared states and failures."""
    with (STUDIES.parent / "register/v1/occurrences.csv").open(encoding="utf8", newline="") as f:
        meanings = {f"I{int(r['input_no']):02d}": r["meaning"] for r in csv.DictReader(f)}
    by_rule = {(r["rule"], r["source"]): r for r in register}
    for left, right in combinations(sorted(meanings), 2):
        row = dict(left=left, name_a=by_rule["through", left]["name"], meaning_a=meanings[left],
                   right=right, name_b=by_rule["through", right]["name"], meaning_b=meanings[right])
        for rule in ("through", "joined"):
            a, b = by_rule[rule, left], by_rule[rule, right]
            if a["vertex"] != b["vertex"]:
                row[rule] = "unreachable"
            else:
                m = int(a["residual"], 2) ^ int(b["residual"], 2)
                row[rule] = f"{m:04b}"
        yield row


def run():
    projection = Projection()
    index = list(projection.inventory())
    register = list(projection.register())
    edges = list(projection.edges())
    walks, squares = signed_walks(edges)
    signatures = list(signature_table(projection, walks))
    require(len({s["relative_sign_bits"] for s in signatures}) == 16, "vertex separation")
    dims = list(dimensions(projection, index, edges))
    punctured = list(punctures())
    groups = {}
    for rule in ("through", "joined"):
        rows = [r for r in register if r["rule"] == rule]
        groups[rule] = {key: len({r[key] for r in rows}) for key in ("word", "vertex")}
    result = dict(register=groups, words=len(index), geometric_translations=16*sum(
        r["valid"] for r in index), signed_edges=len(edges), negative_squares=squares,
        ordered_walks=len(walks), sign_reversals=sum(r["swapped_sign"] != "" for r in walks),
        supplementary_signatures=len(signatures), dimensions=dims, punctures=punctured)
    return {"projection-summary.json": json.dumps(result, indent=2) + "\n",
            "projection-pairs.csv": table(pair_inventory(register)),
            "projection-words.csv": table(index), "projection-register.csv": table(register),
            "projection-edges.csv": table(edges), "projection-walks.csv": table(walks),
            "projection-vertices.csv": table(signatures)}
