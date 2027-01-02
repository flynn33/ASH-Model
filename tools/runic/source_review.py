"""Check the development inventory and preserve the empirical exclusions."""
import csv
from collections import defaultdict
from io import StringIO
from itertools import combinations

from .arg01 import Catalogue, DATA, SYMBOLS, check_digests
from .scale_geometry import cases

DIRECTIONS = {"RUNOR-G88": "rightward", "RUNOR-VG207": "counterclockwise"}
BOUNDARIES = {8: "eight points", 16: "four surviving points", 24: "six points"}
ASSIGNMENT = {"STONE-G88": "development", "DIE-260": "development", "DIE-377": "reserved"}


def validate_splits(rows, sources):
    seen, owners = set(), {}
    for r in rows:
        source, family, role = r["source_id"], r["family_id"], r["role"]
        if source in seen or owners.setdefault(family, role) != role:
            raise ValueError("duplicate source or split family")
        if ASSIGNMENT.get(family) != role:
            raise ValueError("allocation differs from the development protocol")
        seen.add(source)
    if {r["source_id"]: r["family_id"] for r in rows} != {s["source_id"]: s["family_id"] for s in sources}:
        raise ValueError("inventory mismatch")


def tables():
    check_digests()
    registry = Catalogue.load()
    registry.validate()
    splits = [dict(source_id=s["source_id"], object_id=s["object_id"], family_id=s["family_id"],
                   role=ASSIGNMENT[s["family_id"]], derived_from=s["derived_from"]) for s in registry.sources]
    validate_splits(splits, registry.sources)
    sequence = []
    mapping = {}
    for r in registry.forms:
        source = r["source_id"]
        if source not in DIRECTIONS:
            continue
        pos = int(r["row_position"])
        kylver = source == "RUNOR-G88"
        mapping[r["form_id"]] = r["identity_id"]
        sequence.append(dict(source_id=source, form_id=r["form_id"], position=pos,
                             reading=r["token"], status=r["status"], direction=DIRECTIONS[source],
                             separator_after="none reported" if kylver else BOUNDARIES.get(pos, "none reported"),
                             edition_pages="G 88 p.134" if kylver else "Vg 207 pp.374-376"))
    observed = defaultdict(list)
    for key, r in sorted(cases()[0].items()):
        if not r["radii"]:
            continue
        form = key.split("/")[1]
        if form.startswith(("K-", "V-")):
            form = ("G88-A-" if form.startswith("K-") else "VG207-R-")+form[-2:]
        observed[mapping[form]].append(key)
    review = []
    for code in SYMBOLS.values():
        identity = "EF-"+code
        keys = observed[identity]
        reason = "development readings only" if keys else "no machine reading in development"
        review.append(dict(identity_id=identity, machine_readings=len(keys), reading_ids="|".join(keys),
                           primary="excluded", reason=reason))
    unavailable = [dict(left=x["identity_id"], right=y["identity_id"], status="excluded",
                        left_reason=x["reason"], right_reason=y["reason"]) for x, y in combinations(review, 2)]
    return {"sequences.csv": sequence, "splits.csv": splits, "review.csv": review,
            "pair-exclusions.csv": unavailable}


def export(rows):
    out = StringIO()
    writer = csv.DictWriter(out, list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue()


def verify():
    data = tables()
    for name, rows in data.items():
        if (DATA/name).read_text(encoding="utf-8") != export(rows):
            raise ValueError(f"{name} differs from the inventory")
    return {key: len(rows) for key, rows in data.items()}


if __name__ == "__main__":
    print("Verified development records", verify())
