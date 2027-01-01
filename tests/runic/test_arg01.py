"""Acceptance checks for the first Runic Geometry study."""
import json
import shutil
from collections import Counter
from dataclasses import replace

import pytest

from tools.runic.arg01 import DATA, Catalogue, check_digests


def test_stage_1():
    catalogue = Catalogue.load()
    catalogue.validate()
    assert len(catalogue.sources) == 4
    assert len(catalogue.forms) == 96
    assert len({r["family_id"] for r in catalogue.sources}) == 3
    assert Counter(r["status"] for r in catalogue.forms) == {
        "listed": 40, "damaged": 6, "unassigned": 2,
        "older_record": 24, "reconstructed": 24,
    }
    assert len({r["identity_id"] for r in catalogue.forms if r["status"] == "listed"}) == 24
    sources = {r["source_id"]: r for r in catalogue.sources}
    assert sources["RUNOR-NA10"]["derived_from"] == "RUNOR-OG178"
    assert sources["RUNOR-NA10"]["family_id"] == sources["RUNOR-OG178"]["family_id"]
    slots = {r["form_id"]: r for r in catalogue.forms}
    assert slots["G88-A-13"]["token"] == "p"
    assert slots["G88-A-23"]["token"] == "d"
    assert slots["VG207-R-14"]["token"] == "(p)"
    assert slots["VG207-R-23"]["token"] == "(o)"
    for pos in (15, 16):
        assert slots[f"VG207-R-{pos}"]["status"] == "unassigned"

    for field, value in (("locator", " "), ("object_id", "VG207"), ("date_to_ce", "370")):
        bad = [dict(catalogue.sources[0], **{field: value}), *catalogue.sources[1:]]
        with pytest.raises(ValueError):
            replace(catalogue, sources=bad).validate()


@pytest.mark.parametrize("form,field,value", [
    ("G88-A-01", "status", "listed"),
    ("G88-A-02", "form_id", "G88-A-01"),
    ("G88-A-14", "row_position", "13"),
    ("VG207-R-15", "token", "z"),
    ("OG178-R-24", "status", "listed"),
    ("NA10-R-03", "geometry", "measured"),
    ("NA10-R-04", "source_id", "missing"),
])
def test_reject_misassigned_evidence(form, field, value):
    catalogue = Catalogue.load()
    changed = [dict(r, **{field: value}) if r["form_id"] == form else r for r in catalogue.forms]
    with pytest.raises(ValueError):
        replace(catalogue, forms=changed).validate()


def test_incomplete_inventory_and_split_die_fail():
    catalogue = Catalogue.load()
    with pytest.raises(ValueError):
        replace(catalogue, forms=catalogue.forms[:-1]).validate()
    bad = [dict(r, family_id="separate") if r["object_id"] == "NA10" else r
           for r in catalogue.sources]
    with pytest.raises(ValueError):
        replace(catalogue, sources=bad).validate()


def test_gap_labels_follow_the_edition_without_promoting_a_reading():
    catalogue = Catalogue.load()
    changes = {15: ("s", "EF-S"), 16: ("z", "EF-Z")}
    rows = [r.copy() for r in catalogue.forms]
    for row in rows:
        pos = int(row["row_position"])
        if row["source_id"] == "RUNOR-VG207" and pos in changes:
            row["transliteration"], row["identity_id"] = changes[pos]
    with pytest.raises(ValueError, match="inconsistent slot"):
        replace(catalogue, forms=rows).validate()


def test_catalogue_digests_detect_changed_provenance(tmp_path):
    for name in ("sources.csv", "identities.csv", "catalogue.sha256"):
        shutil.copyfile(DATA / name, tmp_path / name)
    check_digests(tmp_path)
    source = tmp_path / "sources.csv"
    source.write_bytes(source.read_bytes().replace(b"SHM 13436", b"SHM 13437"))
    with pytest.raises(ValueError, match="digest mismatch"):
        check_digests(tmp_path)


def test_pilot_candidates_belong_to_one_development_family():
    pilot = json.loads((DATA / "readings.json").read_text(encoding="utf-8"))
    catalogue = Catalogue.load()
    source = next(r for r in catalogue.sources if r["source_id"] == pilot["source_id"])
    assert pilot["use"] == "development"
    assert source["family_id"] == pilot["family_id"] == "STONE-G88"
    forms = {r["form_id"] for r in catalogue.forms if r["source_id"] == source["source_id"]}
    candidates = {r["form_id"] for r in pilot["candidates"]}
    assert len(candidates) == len(pilot["candidates"]) == 3
    assert candidates <= forms
    if pilot["candidate_image"]["registered_image_sha256"] is None:
        assert pilot["readings"] == []
