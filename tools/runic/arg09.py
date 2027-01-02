"""ARG-09 lock independent junction events before scoring their incidence."""
from collections import Counter
from itertools import combinations
import json

from .arg03 import digest, label
from .contact_graph import _labels

RULE = "confirmed-three-segments-v1"


def _contacts(form):
    segments, contacts = form["segments"], form["contacts"]
    if not isinstance(segments, dict) or not isinstance(contacts, list):
        raise ValueError("expected a segment map and contact list")
    for key, feature in segments.items():
        label(key)
        if feature is not None and (type(feature) is not int or feature not in range(1, 8)):
            raise ValueError("expected mutable feature or null")
    seen = set()
    for contact in contacts:
        key = label(contact["id"])
        ids = _labels(contact["segments"])
        options = _labels(contact["alternatives"])
        if (key in seen or len(ids) < 2 or not ids <= segments.keys()
                or not options <= {"junction", "crossing"}):
            raise ValueError("duplicate event or invalid contact references")
        seen.add(key)
        features = [segments[k] for k in sorted(ids)]
        reason = None
        if len(options) > 1:
            reason = "ambiguous contact"
        elif "junction" not in options:
            reason = "crossing"
        elif len(ids) != 3:
            reason = "arity"
        elif None in features:
            reason = "unmapped segment"
        elif len(set(features)) != 3:
            reason = "repeated feature"
        yield dict(contact=key, segments=sorted(ids), features=features, reason=reason,
                   triple=None if reason else sorted(features))


def inventory(forms):
    """Record every exclusion without loading the line or permutation tables."""
    events, seen = [], set()
    for form in forms:
        obj, key = label(form["object"]), label(form["form"])
        if (obj, key) in seen:
            raise ValueError("duplicate source form")
        seen.add((obj, key))
        for event in _contacts(form):
            events.append(dict(object=obj, form=key, **event))
    return events


def lock(forms):
    return digest(dict(rule=RULE, forms=forms, events=inventory(forms)))


def _score(events):
    from .arg04 import LINES, POINTS, global_null

    counts = Counter(tuple(e["triple"]) for e in events if not e["reason"])
    lines = sorted(counts.keys() & LINES)
    pairs = {pair for line in lines for pair in combinations(line, 2)}
    exclusions = Counter(e["reason"] for e in events if e["reason"])
    result = global_null(counts.elements())
    result.update(distinct_lines=len(lines), covered_pairs=len(pairs), exclusions=dict(exclusions),
                  frequencies=[dict(triple=list(t), count=n, hit=t in LINES) for t, n in sorted(counts.items())],
                  missing_lines=[list(t) for t in sorted(LINES-counts.keys())],
                  missing_pairs=[list(p) for p in combinations(POINTS, 2) if p not in pairs])
    return result


def analyze(forms, expected_digest):
    """Require the previously sealed extraction, including empty source records."""
    if lock(forms) != expected_digest:
        raise ValueError("event lock mismatch")
    events = inventory(forms)
    objects = {key: _score([e for e in events if e["object"] == key])
               for key in sorted({f["object"] for f in forms})}
    once = {(e["object"], tuple(e["triple"])): e for e in events if e["triple"]}
    return dict(rule=RULE, input_sha256=expected_digest,
                forms=[dict(object=f["object"], form=f["form"], contacts=len(f["contacts"])) for f in forms],
                events=events, objects=objects, pooled=_score(events),
                distinct_per_object=_score(list(once.values())))


def control_forms():
    """All 35 possible triples once each, defined without a line table."""
    return [dict(object="fixture", form=str(i), segments=dict(zip("abc", triple)),
                 contacts=[dict(id="1", segments=list("abc"), alternatives=["junction"])])
            for i, triple in enumerate(combinations(range(1, 8), 3), 1)]


if __name__ == "__main__":
    forms = control_forms()
    result = analyze(forms, lock(forms))["pooled"]
    print(json.dumps({"synthetic": {k: v for k, v in result.items() if k != "frequencies"}}, indent=2))
