"""Count segment components under the explicit ARG-01 contact alternatives."""
from collections import Counter


def _labels(values):
    if (not isinstance(values, list) or not values
            or any(not isinstance(x, str) or not x.strip() for x in values)
            or len(set(values)) != len(values)):
        raise ValueError("expected a nonempty list of distinct labels")
    return frozenset(values)


def _join(partition, members):
    """Merge every component touched by a declared junction."""
    touched = frozenset(block for block in partition if block & members)
    return (partition - touched) | {frozenset().union(*touched)}


def analyze(geometry: dict) -> dict:
    """Count assignments per partition of segment IDs, ignoring coordinates and gaps.

    A crossing adds no links. For multiway crossings the records lack pairings
    between incoming and outgoing segments, so this cannot count physical paths.
    """
    segments, contacts = geometry.get("segments"), geometry.get("contacts")
    if (not isinstance(segments, list) or not isinstance(contacts, list)
            or any(not isinstance(row, dict) for row in segments + contacts)):
        raise ValueError("expected segment and contact records")
    ids = _labels([s.get("id") for s in segments])
    separate = frozenset(frozenset([i]) for i in ids)
    states = Counter({separate: 1})
    choices = multiway = 0
    for contact in contacts:
        members = _labels(contact.get("segments"))
        options = _labels(contact.get("alternatives"))
        if len(members) < 2 or not members <= ids or not options <= {"crossing", "junction"}:
            raise ValueError("invalid segment reference or contact decision")
        choices += len(options) == 2
        multiway += "crossing" in options and len(members) > 2
        updated = Counter()
        for partition, weight in states.items():
            if "crossing" in options:
                updated[partition] += weight
            if "junction" in options:
                updated[_join(partition, members)] += weight
        states = updated

    hist = Counter()
    for partition, weight in states.items():
        hist[len(partition)] += weight
    return dict(assignments=hist.total(), partitions=len(states), counts=sorted(hist),
                choices=choices, multiway=multiway,
                histogram={str(n): hist[n] for n in sorted(hist)})
