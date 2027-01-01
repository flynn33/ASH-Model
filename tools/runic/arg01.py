"""Offline checks for the ARG-01 catalogue. Textual records are not stroke data."""
from __future__ import annotations

import argparse
import csv
import hashlib
import re
from collections import Counter
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from uuid import UUID

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "docs/ash-runic-geometry/studies/ARG-01"
SYMBOLS = dict(zip("fuþarkgwhnijïpzstbemlŋdo",
                   "F U TH A R K G W H N I J IH P Z S T B E M L NG D O".split(), strict=True))
SOURCE_FIELDS = (
    "source_id object_id impression_id family_id edition_id siglum aliases accession locality "
    "province country material date_from_ce date_to_ce date_note attribution locator record_uri "
    "scope transcription evidence_basis derived_from caution rights checked"
)
# Normalization supplies labels for the two unidentified signs in Vg 207.
GAP_LABELS = {("RUNOR-VG207", 15): "z", ("RUNOR-VG207", 16): "s"}
FORM_FIELDS = "identity_id transliteration source_id form_id row_position token status geometry"


def read_table(path: Path, fields: str) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        if reader.fieldnames != fields.split():
            raise ValueError(f"{path.name}: unexpected header")
        return list(reader)


def require_unique(rows, keys):
    for key in keys:
        if len({row[key] for row in rows}) != len(rows):
            raise ValueError(f"duplicate {key}")


def parse_row(source):
    text = source["transcription"]
    basis = source["evidence_basis"]
    if basis not in {"direct_text", "lost_record", "derived_text"}:
        raise ValueError(f"invalid basis for {source['source_id']}")
    if basis == "lost_record":
        if not (text.startswith("[") and text.endswith("]")):
            raise ValueError("missing lost-record brackets")
        text = text[1:-1]
    tokens = re.findall(r"\([a-zþïŋ]\)|[a-zþïŋ-]", text)
    if "".join(tokens) != text or len(tokens) != len(SYMBOLS):
        raise ValueError(f"invalid row for {source['source_id']}")
    return tokens


@dataclass(frozen=True)
class Catalogue:
    sources: list[dict[str, str]]
    forms: list[dict[str, str]]

    @classmethod
    def load(cls, directory: Path = DATA) -> Catalogue:
        return cls(read_table(directory / "sources.csv", SOURCE_FIELDS),
                   read_table(directory / "identities.csv", FORM_FIELDS))

    def validate(self) -> None:
        if not self.sources:
            raise ValueError("empty inventory")
        for rows, fields in ((self.sources, SOURCE_FIELDS), (self.forms, FORM_FIELDS)):
            for n, row in enumerate(rows, 2):
                if row.keys() != set(fields.split()) or any(
                    not v or v != v.strip() for v in row.values()
                ):
                    raise ValueError(f"blank or malformed record at row {n} of {fields.split()[0]}")
        require_unique(self.sources, ("source_id", "object_id", "impression_id", "edition_id",
                                      "accession", "locator", "record_uri"))
        require_unique(self.forms, ("form_id",))
        sources = {s["source_id"]: s for s in self.sources}
        if {r["source_id"] for r in self.forms} != sources.keys():
            raise ValueError("unlinked source or form")
        for source_id, source in sources.items():
            date.fromisoformat(source["checked"])
            if int(source["date_from_ce"]) > int(source["date_to_ce"]):
                raise ValueError(f"{source_id}: reversed date bounds")
            uuid = source["locator"].removeprefix("https://runor.raa.se/inscription?id=")
            record = source["record_uri"].removeprefix("http://kulturarvsdata.se/uu/srdb/")
            if (source["locator"] == uuid or source["record_uri"] == record
                    or str(UUID(uuid)) != uuid or str(UUID(record)) != record
                    or source["edition_id"] != "SRDB-" + record):
                raise ValueError(f"{source_id}: invalid catalogue reference")
            parent = source["derived_from"]
            if source["evidence_basis"] == "derived_text":
                if (parent not in sources or sources[parent]["derived_from"] != "none"
                        or sources[parent]["family_id"] != source["family_id"]):
                    raise ValueError(f"{source_id}: invalid textual dependency")
            elif parent != "none":
                raise ValueError(f"{source_id}: undeclared reconstruction")
            forms = [r for r in self.forms if r["source_id"] == source_id]
            if len(forms) != len(SYMBOLS) or {r["transliteration"] for r in forms} != SYMBOLS.keys():
                raise ValueError(f"{source_id}: incomplete or repeated identity")
            tokens = parse_row(source)
            for pos, form in enumerate(sorted(forms, key=lambda r: int(r["row_position"])), 1):
                self.check_slot(source, form, pos, tokens[pos - 1])

    @staticmethod
    def check_slot(source, form, pos, token):
        symbol = form["transliteration"]
        status = {"lost_record": "older_record", "derived_text": "reconstructed"}.get(
            source["evidence_basis"], "unassigned" if token == "-" else
            "damaged" if token.startswith("(") else "listed")
        # An unassigned mark retains its editorial alignment but no observed letter.
        if (form["row_position"] != str(pos) or form["token"] != token
                or (token != "-" and token.strip("()") != symbol)
                or (token == "-" and GAP_LABELS.get((source["source_id"], pos)) != symbol)
                or form["identity_id"] != "EF-" + SYMBOLS[symbol]
                or form["status"] != status or form["geometry"] != "unmeasured"
                or not form["form_id"].startswith(source["object_id"] + "-")
                or not form["form_id"].endswith(f"-{pos:02d}")):
            raise ValueError(f"{form['form_id']}: inconsistent slot {pos}")


def check_digests(directory: Path = DATA) -> None:
    expected = [hashlib.sha256((directory / name).read_bytes()).hexdigest() + "  " + name
                for name in ("sources.csv", "identities.csv")]
    if (directory / "catalogue.sha256").read_text(encoding="ascii").splitlines() != expected:
        raise ValueError("catalogue digest mismatch")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check-digests", action="store_true")
    args = parser.parse_args()
    catalogue = Catalogue.load()
    catalogue.validate()
    if args.check_digests:
        check_digests()
    print(f"{len(catalogue.sources)} objects, {len({r['family_id'] for r in catalogue.sources})} "
          f"families, {len(SYMBOLS)} identities, {len(catalogue.forms)} catalogue slots")
    print(dict(Counter(r["status"] for r in catalogue.forms)))


if __name__ == "__main__":
    main()
