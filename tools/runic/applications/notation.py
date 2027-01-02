"""ARG-26 B. An engineered visual codec, independent of the rune feature map."""
from dataclasses import dataclass
from itertools import combinations, product
import json

from ash_model import bits, code
from ..geometry.release import table
from ..junction_order import distance2, point


def draw(word):
    """Use a common terminal at y=1 and exact one- and two-unit end margins."""
    stations = enumerate(bits.normalize_bits(word), 1)
    return (((0, 0), (11, 0)),) + tuple(((i, 1), (i, -b)) for i, b in stations)


@dataclass(frozen=True)
class Staff:
    spine: tuple
    teeth: tuple
    word: tuple

    @classmethod
    def parse(cls, lines):
        """Recover station order and T/X roles from unordered straight segments."""
        runs = [(point(a), point(b)) for a, b in lines]
        if len(runs) != 10 or any(a == b for a, b in runs):
            raise ValueError("expected a spine and nine nonempty teeth")
        runs.sort(key=lambda r: distance2(*r))
        a, b = runs.pop()
        dx, dy = b[0] - a[0], b[1] - a[1]
        d = distance2(a, b)

        def project(p):
            x, y = p[0] - a[0], p[1] - a[1]
            return 11 * (x * dx + y * dy) / d, 11 * (y * dx - x * dy) / d

        slots = {}
        side = None
        for u, v in runs:
            i, y = project(u)
            j, z = project(v)
            if i != j or i in slots:
                raise ValueError("skew tooth or duplicate station")
            ends = {y: u, z: v}
            if set(ends) not in ({-1, 1}, {0, 1}, {-1, 0}):
                raise ValueError("unsupported tooth length or placement")
            if 0 in ends:
                if side is not None and side not in ends:
                    raise ValueError("one-sided teeth must share a side")
                side = y + z
            slots[i] = ends

        if set(slots) == set(range(1, 10)):
            order = range(1, 10)
        elif set(slots) == set(range(2, 11)):
            a, b = b, a
            order = range(10, 1, -1)
        else:
            raise ValueError("invalid station spacing or end margins")
        # If all teeth cross, either choice gives a reflected equivalent.
        side = side or 1
        word = tuple(int(0 not in slots[i]) for i in order)
        teeth = tuple((slots[i][side], slots[i][-side * bit])
                      for i, bit in zip(order, word, strict=True))
        return cls((a, b), teeth, word)

    def apply(self, message):
        """Extend a T through the spine or contract a crossing to its midpoint."""
        lines = [self.spine]
        for (u, v), toggle in zip(self.teeth, code.encode(message), strict=True):
            if toggle:
                if distance2(u, v) * 121 == distance2(*self.spine):
                    v = tuple(2 * y - x for x, y in zip(u, v))
                else:
                    v = tuple((x + y) / 2 for x, y in zip(u, v))
            lines.append((u, v))
        return tuple(lines)


def transformed(lines):
    """Mix a scaled reflection, translation, segment shuffle and endpoint reversal."""
    def move(x, y):
        return 3 * x + 4 * y + 7, 4 * x - 3 * y - 11

    return tuple(tuple(move(*p) for p in reversed(line)) for line in reversed(lines))


def malformed():
    lines = draw((0,) * 9)
    yield "missing", lines[:-1]
    yield "extra", lines + (((10, 1), (10, 0)),)
    yield "duplicate", lines[:-1] + (lines[1],)
    yield "zero length", lines[:-1] + (((9, 0), (9, 0)),)
    yield "equal margins", (((-0.5, 0), (10.5, 0)),) + lines[1:]
    yield "skew", lines[:-1] + (((8, 1), (9, 0)),)
    yield "short gap", lines[:-1] + (((9, 1), (9, 0.25)),)
    yield "unequal arms", lines[:-1] + (((9, 1), (9, -2)),)
    yield "inconsistent side", lines[:-1] + (((9, -1), (9, 0)),)


def recover(received, anchor=None):
    """Never infer a missing anchor from the received bits."""
    if anchor is None:
        return None
    return code.decode_affine(received, anchor)


def recovery_table(states):
    """Flip stored bits including position nine, without recomputing parity."""
    anchors = sorted({code.coset_representative(s) for s in states})
    for anchor in anchors:
        for count in range(3):
            row = dict(anchor="".join(map(str, anchor)), flips=count, cases=0,
                       parity_rejected=0, exact=0, corrected=0, uncorrectable=0,
                       unknown_anchor_abstained=0)
            for original in code.orbit(anchor):
                for positions in combinations(range(9), count):
                    received = original
                    for i in positions:
                        received = bits.flip_bit(received, i)
                    result = recover(received, anchor)
                    expected = original if count <= 1 else None
                    if (result.status != ("exact", "corrected", "uncorrectable")[count]
                            or result.recovered_state != expected):
                        raise ValueError("unexpected affine recovery")
                    row["cases"] += 1
                    row[result.status] += 1
                    row["parity_rejected"] += int(not bits.is_integrity_valid(received))
                    row["unknown_anchor_abstained"] += int(recover(received) is None)
            yield row


def run():
    """Check operations on perturbed poses and compose their measured transitions."""
    states = []
    rows = []
    moves = {}
    messages = list(product((0, 1), repeat=4))
    for index in range(512):
        word = bits.int_to_bits(index)
        lines = draw(word)
        plain = Staff.parse(lines)
        posed = Staff.parse(transformed(lines))
        if plain.word != word or posed.word != word:
            raise ValueError("station readback failed")
        valid = bits.is_integrity_valid(word)
        row = dict(index=index, read="".join(map(str, plain.word)),
                   transformed="".join(map(str, posed.word)), valid=int(valid))
        rows.append(row)
        if valid:
            states.append(word)
        for message in messages:
            column = "m" + "".join(map(str, message))
            if not valid:
                row[column] = ""
                continue
            result = Staff.parse(posed.apply(message)).word
            if result != code.translate(word, code.encode(message)):
                raise ValueError("contact edit disagrees with translation")
            moves[word, message] = result
            row[column] = bits.bits_to_int(result)
    compositions = 0
    for word, m, n in product(states, messages, messages):
        if moves[moves[word, m], n] != moves[word, bits.xor_bits(m, n)]:
            raise ValueError("composition failed")
        compositions += 1

    rejected = {}
    for name, lines in malformed():
        try:
            Staff.parse(lines)
        except ValueError as error:
            rejected[name] = str(error)
        else:
            raise ValueError(f"accepted malformed drawing {name}")
    recovery = list(recovery_table(states))
    totals = {}
    for count in range(3):
        group = [r for r in recovery if r["flips"] == count]
        totals[count] = {key: sum(r[key] for r in group) for key in group[0]
                         if key not in ("flips", "anchor")}
    summary = dict(raw_words=len(rows), transformed_words=len(rows),
                   admissible=len(states), translations=len(moves),
                   compositions=compositions, rejected=rejected,
                   anchors=len(recovery) // 3, recovery_by_flips=totals)
    return {"notation-words.csv": table(rows), "notation-recovery.csv": table(recovery),
            "notation-summary.json": json.dumps(summary, indent=2) + "\n"}
