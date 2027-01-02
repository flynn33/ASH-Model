"""One simultaneous endpoint placement for the four Kylver 07 readings."""
from copy import deepcopy
from fractions import Fraction


# Reader A's recorded landmarks. Run order is s1, s2, ... with the endpoints
# in submission order, following compare_machine.MATCHES and atlas.json.
_LANDMARKS = {"ul": (12, 27), "ur": (70, 34), "center": (35, 115),
              "ll": (12, 196), "lr": (67, 199)}
_SPLIT = (("ul", "center"), ("center", "lr"), ("ur", "bend"),
          ("bend", "center"), ("center", "ll"))
_RUNS = {
    "A": (("ul", "center"), ("ur", "center"), ("center", "ll"), ("center", "lr")),
    "B": _SPLIT,
    "C": _SPLIT,
    "D": (("ul", "center"), ("center", "lr"), ("ur", "center"), ("center", "ll")),
}


def _place(case, reader):
    g = deepcopy(case["geometry"])
    radii = case["radii"]
    roles = {f"s{i}": pair for i, pair in enumerate(_RUNS[reader], 1)}
    expected = "machine.json" if reader in "AB" else "atlas.json"
    if (case["source"] != expected or case["status"] != "recorded"
            or case["axes"] != "x right, y down" or g["units"] != "px" or g["gaps"]
            or len(g["segments"]) != len(roles) or radii.keys() != roles.keys()
            or {s["id"] for s in g["segments"]} != roles.keys()):
        raise ValueError("expected the recorded gap-free Kylver 07 runs")

    targets = _LANDMARKS.copy()
    if reader in "BC":
        # Keep each reader's extra point on the upper-right arm.
        t = Fraction(1, 5 if reader == "B" else 3)
        targets["bend"] = tuple(u+t*(v-u) for u, v in zip(targets["ur"], targets["center"]))

    sites = {}
    for run in g["segments"]:
        key = run["id"]
        for i, (name, p, r) in enumerate(zip(roles[key], run["ends"], radii[key], strict=True)):
            if sites.setdefault(name, p) != p:
                raise ValueError("inconsistent shared endpoint")
            q = targets[name]
            if (type(r) is not int or r < 0 or
                    sum((x-y)**2 for x, y in zip(p, q, strict=True)) > r*r):
                raise ValueError(f"{reader}/{key} endpoint {i} outside its disk")
            run["ends"][i] = list(q)

    contacts = {"center", "bend"} & targets.keys()
    for contact in g["contacts"]:
        labels = [name for name in contacts if sites[name] == contact["point"]]
        if len(labels) != 1:
            raise ValueError("unexpected Kylver 07 contact")
        name = labels[0]
        incident = sorted(k for k, names in roles.items() if name in names)
        if sorted(contact["segments"]) != incident:
            raise ValueError("contact incidence differs from the recorded runs")
        contact["point"] = list(targets[name])
        contacts.remove(name)
    if contacts:
        raise ValueError("missing Kylver 07 contact")
    return g


def witness(records):
    """Keep all segments and contact choices. Only move supported endpoints on copies."""
    placed = {}
    for reader in _RUNS:
        key = reader + "/G88-A-07"
        placed[key] = _place(records[key], reader)
    return placed
