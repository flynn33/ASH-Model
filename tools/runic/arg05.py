"""Replay overlays, paths and two distinct error channels on constructed stars."""
from collections import Counter
from itertools import combinations

from . import arg02, arg03
from ash_model import code
from ash_model.bits import flip_bit

GENERATORS = ("1000", "0100", "0010", "0001")


def combine(left, right, *, cancel):
    a, b = arg02.rays(left), arg02.rays(right)
    tips = a ^ b if cancel else a | b
    lines = [(arg02.ORIGIN, t) for t in sorted(tips)]
    x, y = [int(arg02.encode(d)[:8], 2) for d in (left, right)]
    predicted = arg02.payload(format(x ^ y if cancel else x | y, "08b"))
    actual = arg02.encode(lines) if lines else None
    if lines and predicted != actual:
        raise ValueError("overlay disagrees with remeasurement")
    return dict(feature_word=predicted, remeasured=actual, drawing=lines,
                failure=None if lines else "empty drawing")


def branch(root):
    """Expand all four row messages twice, keeping repeated states and reversals."""
    arg03.describe(root)
    rows = []
    current = {"root": root}
    for depth in (1, 2):
        following = {}
        for parent, state in current.items():
            for msg in GENERATORS:
                transform = code.encode(tuple(map(int, msg)))
                child = arg03.display(code.translate(tuple(map(int, state)), transform))
                key = parent + "/" + msg
                following[key] = child
                rows.append(dict(depth=depth, path=key, parent=parent, message=msg,
                                 mask=arg03.display(transform), state=child, drawable="1" in child))
        current = following
    return rows


def edits(lines):
    present = arg02.rays(lines)
    lines = [(arg02.ORIGIN, t) for t in arg02.TIPS if t in present]
    for i, t in enumerate(arg02.TIPS, 1):
        ray = (arg02.ORIGIN, t)
        if t in present:
            rest = [pair for pair in lines if pair != ray]
            yield "remove", i, rest
            yield "displace", i, rest + [(arg02.ORIGIN, (t[0]+1, t[1]))]
        else:
            yield "add", i, lines + [ray]


def recover(state, received, names):
    anchor = code.coset_representative(tuple(map(int, state)))
    result = code.decode_affine(tuple(map(int, received)), anchor)
    if not result.succeeded:
        return "decoder rejection"
    restored = arg03.display(result.recovered_state)
    if restored != state:
        return "wrong state"
    return "unique" if len(names.get(restored, [])) == 1 else "state only"


def trials(lines, names):
    state = arg02.encode(lines)
    for i in range(9):
        changed = arg03.display(flip_bit(tuple(map(int, state)), i))
        yield "stored", i+1, changed, recover(state, changed, names)
    for action, index, moved in edits(lines):
        try:
            changed = arg02.encode(moved)
        except ValueError:
            yield action, index, None, "unrepresentable"
        else:
            yield action, index, changed, recover(state, changed, names)


def audit():
    drawings = arg02.controls()
    roots = {k: arg02.encode(v) for k, v in drawings.items()}
    names = {x: [k for k, w in roots.items() if w == x] for x in roots.values()}
    overlays, paths, damage, frequency = [], [], [], {}
    for mode, cancel in (("union", False), ("cancel", True)):
        counts = Counter()
        for a, b in combinations(drawings, 2):
            item = combine(drawings[a], drawings[b], cancel=cancel)
            if item["remeasured"]:
                counts[item["remeasured"]] += 1
            overlays.append(dict(first=a, second=b, rule=mode, **item))
        frequency[mode] = dict(drawable=sum(counts.values()), distinct=len(counts),
                               repeated_outputs=sum(n > 1 for n in counts.values()))
    by_channel = {}
    for key, lines in drawings.items():
        paths.extend(dict(root=key, **p) for p in branch(roots[key]))
        for channel, index, changed, outcome in trials(lines, names):
            damage.append(dict(root=key, channel=channel, index=index, received=changed, outcome=outcome))
            by_channel.setdefault(channel, Counter())[outcome] += 1
    totals = dict(overlays=frequency, trials=by_channel, paths=len(paths),
                  distinct_states=len({p["state"] for p in paths}),
                  distinct_drawings=len({p["state"] for p in paths if p["drawable"]}),
                  undrawable_paths=sum(not p["drawable"] for p in paths))
    return dict(totals=totals, overlays=overlays, paths=paths, damage=damage)
