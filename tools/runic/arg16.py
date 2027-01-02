"""Reconcile published Kylver–Grumpan comparisons with the source catalogue."""
import argparse
from hashlib import sha256
import json

from .arg01 import Catalogue, DATA, check_digests, read_table
from .score_bounds import comparisons
from .source_review import export, validate_splits


OUTPUT = DATA.parent / "ARG-16" / "identity-audit.csv"
BOUNDS_SHA256 = "ac73a68816575a230086b43ed1e4419870c7c6aa6c90123c575d235a114f8dae"


def inventory(catalogue, splits):
    """Associate each form with its attested identity and verified source family."""
    catalogue.validate()
    validate_splits(splits, catalogue.sources)
    sources = {s["source_id"]: s for s in catalogue.sources}
    families = {}
    for row in splits:
        source = sources[row["source_id"]]
        if any(row[k] != source[k] for k in ("object_id", "derived_from")):
            raise ValueError("split provenance differs from catalogue")
        if row["role"] == "development":
            families[row["source_id"]] = row["family_id"]
    return {form["form_id"]: (form["identity_id"], families[form["source_id"]])
            for form in catalogue.forms if form["source_id"] in families
            and form["status"] == "listed"}


def audit(directory=DATA):
    check_digests(directory)
    split_fields = "source_id object_id family_id role derived_from"
    forms = inventory(Catalogue.load(directory), read_table(directory / "splits.csv", split_fields))
    raw = (directory / "bounds.json").read_bytes()
    if sha256(raw).hexdigest() != BOUNDS_SHA256:
        raise ValueError("published endpoint comparisons changed")
    saved = json.loads(raw)
    records = saved["records"]
    rows = []
    for group, left, right in comparisons(records):
        if not group.startswith("objects_"):
            continue
        result = saved["comparisons"][group][left + " | " + right]
        row = {"comparison": group}
        for side, key in (("left", left), ("right", right)):
            form = key.split("/")[1]
            if form not in forms:
                raise ValueError(f"missing listed development form: {form}")
            identity, family = forms[form]
            record = records[key]
            row[side + "_reading"] = key
            row[side + "_packet"] = record["source"]
            row[side + "_family"] = family
            row[side + "_identity"] = identity
            row[side + "_status"] = record["status"]
            row[side + "_gaps"] = record["gaps"]
        if row["left_family"] == row["right_family"]:
            raise ValueError("comparison reuses a source family")
        row["identity_match"] = "same" if row["left_identity"] == row["right_identity"] else "different"
        row.update({k: result[k] for k in ("direction", "hull", "joint")})
        rows.append(row)
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare with the published audit")
    args = parser.parse_args()
    results = audit()
    table = export(results)
    if args.check:
        if OUTPUT.read_bytes() != table.encode("utf-8"):
            raise SystemExit("identity-audit.csv differs from replay")
        print(f"Verified {len(results)} development comparisons")
    else:
        print(table, end="")
