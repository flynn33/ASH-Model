"""ARG-10 transfer controls. Predict from a labelled training pair and a new input."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import permutations
import json

from .arg03 import code, describe, digest, display, label, pair


def operator(left, right):
    p = pair(left, right)
    status = "collision" if p["collision"] else "translation" if p["same_orbit"] else "forbidden"
    return dict(status=status, difference=p["difference"], message=p["message"])


def forecast(training, applications):
    """One relation per batch. Inputs contain no target state or inverse catalogue."""
    if set(training) != {"source", "target", "family", "left", "right"}:
        raise ValueError("unexpected training fields")
    ids = {label(training["source"]), label(training["target"])}
    if len(ids) != 2:
        raise ValueError("training needs two identities")
    family = label(training["family"])
    op = operator(training["left"], training["right"])
    reserved, families, results = set(), set(), {}
    for row in applications:
        if set(row) != {"trial", "source", "target", "family", "stratum", "state"}:
            raise ValueError("unexpected prediction input")
        trial = label(row["trial"])
        if trial in results:
            raise ValueError("duplicate application")
        source, target = label(row["source"]), label(row["target"])
        group = label(row["family"])
        state = describe(row["state"])["state"]
        reason = None
        if source == target:
            reason = "same identity"
        elif source == training["target"] and target == training["source"]:
            reason = "reversal"
        elif {source, target} & ids:
            reason = "shared identity"
        elif group == family:
            reason = "dependent copy"
        elif op["status"] != "translation":
            reason = op["status"]
        elif {source, target} & reserved or group in families:
            raise ValueError("applications for shuffling must be disjoint")
        prediction = None
        if reason is None:
            reserved.update((source, target))
            families.add(group)
            prediction = f"{int(state, 2) ^ int(op['difference'], 2):09b}"
        results[trial] = dict(target=target, stratum=label(row["stratum"]), prediction=prediction, reason=reason)
    return dict(operator=op, input_sha256=digest([training, applications]), trials=results)


def score(forecasts, expected_digest, drawings):
    """Evaluate a sealed forecast and shuffle distinct targets within fixed strata."""
    if digest(forecasts) != expected_digest:
        raise ValueError("forecast digest mismatch")
    by_state = defaultdict(list)
    for identity, state in drawings.items():
        by_state[describe(state)["state"]].append(label(identity))
    strata, records = defaultdict(list), {}
    for k, trial in forecasts["trials"].items():
        p, target = trial["prediction"], trial["target"]
        if p is None:
            records[k] = dict(status="abstain", reason=trial["reason"])
            continue
        if target not in drawings:
            raise ValueError("missing scheduled target")
        answer = drawings[target]
        strata[trial["stratum"]].append((p, answer))
        status = "miss" if p != answer else "unique" if len(by_state[p]) == 1 else "ambiguous"
        records[k] = dict(status=status, candidates=sorted(by_state[p]), prediction=p, answer=answer)
    hist = Counter({0: 1})
    for batch in strata.values():
        predicted, answers = zip(*batch)
        local = Counter(sum(x == y for x, y in zip(predicted, perm)) for perm in permutations(answers))
        combined = Counter()
        for i, count in hist.items():
            for j, weight in local.items():
                combined[i+j] += count*weight
        hist = combined
    status = Counter(r["status"] for r in records.values())
    n = len(records)-status["abstain"]
    hits = status["unique"] + status["ambiguous"]
    tail = sum(v for s, v in hist.items() if s >= hits)
    return dict(scheduled=len(records), predicted=n, state_hits=hits, unique_hits=status["unique"],
                trials=records, shuffled_hits={str(k): hist[k] for k in sorted(hist)},
                upper_tail=str(Fraction(tail, hist.total())) if n else None)


def composition():
    """Check canonical action, inverse and composition including the neutral mask."""
    words = {int(display(w), 2): w for w in code.CODEWORDS}
    inverse = composed = 0
    for x in range(512):
        if x.bit_count() % 2:
            continue
        state = tuple(map(int, f"{x:09b}"))
        images = {w: int(display(code.translate(state, mask)), 2) for w, mask in words.items()}
        for a, y in images.items():
            if y ^ a != x or (y ^ x) & 2:
                raise ValueError("inverse or coordinate-eight failure")
            inverse += 1
            for b in words:
                if a ^ b not in images or y ^ b != images[a ^ b]:
                    raise ValueError("composition failure")
                composed += 1
    return dict(inverse=inverse, composition=composed)


def controls():
    training = dict(source="x", target="y", family="T", left="000110110", right="101100010")
    applications = [
        dict(trial="first", source="a", target="b", family="U", stratum="one", state="000000000"),
        dict(trial="second", source="c", target="d", family="V", stratum="one", state="000000011"),
        dict(trial="third", source="e", target="f", family="W", stratum="two", state="000000101"),
        dict(trial="reverse", source="y", target="x", family="T", stratum="one", state="101100010"),
        dict(trial="shared", source="x", target="j", family="Z", stratum="one", state="000110110"),
        dict(trial="copy", source="k", target="l", family="T", stratum="one", state="000110110")]
    return training, applications


def audit():
    training, applications = controls()
    forecasts = forecast(training, applications)
    sealed = digest(forecasts)
    drawings = {"b": "101010100", "copy-b": "101010100", "d": "101010111", "f": "000000000"}
    return dict(checks=composition(), positive=forecasts["operator"],
                negative=operator(training["left"], "101100100"), zero=operator(training["left"], training["left"]),
                forecast_sha256=sealed, transfer=score(forecasts, sealed, drawings))


if __name__ == "__main__":
    print(json.dumps({"synthetic": audit()}, indent=2))
