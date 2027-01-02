"""ARG-03 catalogue and exhaustive pair audit. CLI uses synthetic controls only."""
from collections import Counter
import csv
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from ash_model import code
from ash_model.bits import bits_to_int, is_integrity_valid


def display(bits):
    return "".join(map(str, bits))


MESSAGES = {bits_to_int(word): display(message) for message, word in code.MESSAGE_CODEWORD_PAIRS}


def digest(data):
    """Hash a JSON value independently of whitespace or field order."""
    return sha256(json.dumps(data, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def label(value):
    if not isinstance(value, str) or not value or value.strip() != value:
        raise ValueError("expected a nonempty label without outer whitespace")
    return value


def describe(state):
    if not isinstance(state, str) or len(state) != 9 or set(state) - {"0", "1"}:
        raise ValueError("expected nine displayed binary digits")
    bits = tuple(map(int, state))
    if not is_integrity_valid(bits):
        raise ValueError("state fails parity")
    decoded = code.decode(bits)
    rep = min(int(state, 2) ^ word for word in MESSAGES)
    return dict(state=state, features=state[:8], parity=state[8], representative=f"{rep:09b}",
                syndrome=display(code.syndrome(bits)), distance=decoded.distance, decode=decoded.status)


def _difference(a, b):
    delta = int(a["state"], 2) ^ int(b["state"], 2)
    changed = [i for i in range(1, 10) if delta & (1 << (9-i))]
    member = delta in MESSAGES
    if not member == (a["representative"] == b["representative"]) == (a["syndrome"] == b["syndrome"]):
        raise ValueError("inconsistent orbit, difference and syndrome checks")
    k = sum(i <= 7 for i in changed)
    eligible = 8 not in changed and k in (3, 4)
    category = "collision" if not delta else "eligible" if eligible else "other"
    return dict(difference=f"{delta:09b}", support=changed, mutable_changes=k, same_orbit=member,
                message=MESSAGES.get(delta) if delta else None, collision=not delta,
                eligible=eligible, category=category)


def pair(left, right):
    return _difference(describe(left), describe(right))


def inventory(rows, slots):
    """Require the complete slot list, including explicit missing records."""
    if len(slots) != 24 or len({label(s) for s in slots}) != 24:
        raise ValueError("need 24 distinct identity slots")
    keyed, forms, observations = {}, set(), set()
    for row in rows:
        if set(row) != {"identity", "form", "observation", "family", "state", "reason"}:
            raise ValueError("invalid inventory fields")
        identity = label(row["identity"])
        if identity in keyed or identity not in slots:
            raise ValueError("duplicated or unregistered identity")
        if row["state"] is None:
            label(row["reason"])
        else:
            if row["reason"] not in (None, ""):
                raise ValueError("excluded row cannot supply an outcome")
            label(row["family"])
            form, observation = label(row["form"]), label(row["observation"])
            if form in forms or observation in observations:
                raise ValueError("duplicated primary form or observation")
            forms.add(form)
            observations.add(observation)
        keyed[identity] = row
    if set(slots) != keyed.keys():
        raise ValueError("missing slot requires an explicit record")
    return [keyed[k] for k in sorted(keyed)]


def audit(rows, *, encoding, slots):
    """Compute descriptors only after validating all assignments and exclusions."""
    ordered = inventory(rows, slots)
    fingerprint = digest(dict(encoding=label(encoding), slots=slots, rows=ordered))
    with (ROOT / "data/ash-state-reference.csv").open(encoding="utf-8", newline="") as stream:
        reference = {r["bits"]: r for r in csv.DictReader(stream)}
    states, pairs = [], []
    for row in ordered:
        item = dict(row, encoding=encoding)
        if item["state"] is not None:
            item.update(describe(item["state"]))
            ref = reference[item["state"]]
            if (ref["integrity_valid"] != "1" or item["representative"] != ref["coset_representative"]
                    or item["distance"] != int(ref["nearest_code_distance"]) or item["decode"] != ref["decoder_status"]):
                raise ValueError("state disagrees with the ASH reference")
        states.append(item)
    for a, b in combinations(states, 2):
        row = dict(left=a["identity"], right=b["identity"], left_state=a["state"], right_state=b["state"])
        reasons = {r["identity"]: r["reason"] for r in (a, b) if r["state"] is None}
        if reasons:
            row.update(category="missing", reasons=reasons, eligible=False)
        else:
            row.update(_difference(a, b))
        pairs.append(row)
    counts = Counter(p["category"] for p in pairs)
    return dict(input_sha256=fingerprint, states=states, pairs=pairs,
                counts={k: counts[k] for k in ("missing", "collision", "eligible", "other")})


def control_rows():
    """Six synthetic states, including a duplicate and a nonzero all-mutable translation."""
    words = ("000000000", "110000101", "001111000", "000000000", "000000011", "111111101")
    slots = [f"fixture-{n:02}" for n in range(1, 25)]
    rows = []
    for i, key in enumerate(slots):
        state = words[i] if i < len(words) else None
        rows.append(dict(identity=key, form=f"f{i}", observation=f"o{i}", family="synthetic",
                         state=state, reason=None if state else "fixture gap"))
    return dict(rows=rows, slots=slots, encoding="finite-control-v1")


if __name__ == "__main__":
    print(json.dumps({"synthetic": audit(**control_rows())["counts"]}, indent=2))
