"""Acceptance checks for the first Runic Geometry study."""
import json
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from dataclasses import replace

import pytest

from tools.runic.arg01 import (
    DATA, Catalogue, Crop, Segment, check_digests, correction_input, measure_band,
    replay_correction, verify_correction,
)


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


def test_registered_crop_round_trip_on_every_pixel():
    pilot = json.loads((DATA / "readings.json").read_text(encoding="utf-8"))
    photo = pilot["candidate_image"]
    assert photo["registered_image_sha256"] == (
        "f5f88ef88b436e27e52ba47b43a9b9b610112b2dfd9a4dc25566823a06f9fa53")
    assert photo["incision_status"] == "unverified"
    assert len({c["crop_sha256"] for c in pilot["candidates"]}) == 3
    pixels = set()
    for item in pilot["candidates"]:
        left, top, right, bottom = item["rect_xyxy"]
        crop = Crop(left, top, right, bottom)
        crop.validate(photo["listed_pixels"])
        for x in range(left, right):
            for y in range(top, bottom):
                local = crop.translate([x, y], inverse=True)
                assert local == [x - left, y - top]
                assert crop.translate(local) == [x, y]
                pixels.add((x, y))
    assert len(pixels) == 52864


def test_grid_constructions_and_vector_lines_agree():
    examples = json.loads((DATA / "constructions.json").read_text(encoding="utf-8"))
    assert examples["role"] == "constructed grid examples only"
    svg = ET.parse(DATA / "segments.svg")
    assert [(e["label"], len(e["segments"])) for e in examples["examples"]] == [
        ("I", 1), ("G", 2), ("F", 3)]
    for model in examples["examples"]:
        segments = {r["id"]: Segment.from_record(r) for r in model["segments"]}
        group = svg.find(f".//*[@id='model-{model['label']}']")
        assert group.attrib["transform"] == "scale(26 -26)"
        assert len(group) == len(segments) == len(model["segments"])
        for element in group:
            assert element.tag == "{http://www.w3.org/2000/svg}line"
            line = segments[element.attrib["id"].split("-")[1]]
            assert [int(element.attrib[k]) for k in ("x1", "y1", "x2", "y2")] == [
                *line.start, *line.end]
        for contact in model["contacts"]:
            assert all(segments[key].contains(contact["point"]) for key in contact["segments"])
    assert examples["examples"][1]["contacts"] == [
        {"point": [2, 4], "segments": ["a", "b"], "alternatives": ["crossing", "junction"]}]


def test_synthetic_geometry_preserves_unknowns_and_topology():
    sample = {"units": "px", "segments": [
        {"id": "a", "ends": [[1, 1], [9, 9]]},
        {"id": "b", "ends": [[1, 9], [9, 1]]}],
        "gaps": [{"status": "unknown", "adjacent": ["a"], "ends": [[9, 9], None]}],
        "contacts": [{"point": [5, 5], "segments": ["a", "b"],
                      "alternatives": ["crossing", "junction"]}]}
    crop = Crop(13, 27, 25, 38)
    exported = json.loads(json.dumps(crop.transform(sample)))
    assert exported["contacts"][0]["point"] == [18, 32]
    assert exported["contacts"][0]["alternatives"] == ["crossing", "junction"]
    assert exported["gaps"][0]["ends"] == [[22, 36], None]
    assert crop.transform(exported, inverse=True) == sample
    with pytest.raises(ValueError):
        crop.transform(dict(sample, units="mm"))
    with pytest.raises(ValueError):
        crop.translate([12, 3])
    with pytest.raises(ValueError):
        Crop(0, -1, 10, 10).validate([12, 12])


@pytest.mark.parametrize("ends", [
    [[1, 1], [1, 1]], [[1, 1], [2, 3], [4, 4]], [[1, 1], [float("nan"), 1]],
    [[1, 1], None], [[0, False], [4, 3]],
])
def test_invalid_segments_are_rejected(ends):
    with pytest.raises(ValueError):
        Segment.from_record({"id": "a", "ends": ends})
    with pytest.raises(ValueError):
        Segment.from_record({"id": "a", "ends": [[1, 2], [3, 4]], "curve": [2, 2]})


def test_band_correction_keeps_tilt_and_stops_at_ambiguity():
    # Exactly three dark pixels per run. The fourth row has two competing runs.
    rows = [[765] * 10 for _ in range(6)]
    for y, starts in enumerate([[1], [1], [3], [3, 7], [3], [4]]):
        for start in starts:
            for x in range(start, start + 3):
                rows[y][x] = 60
    summary, samples = measure_band(rows, 60)
    assert samples == [(0, 1, 3), (1, 1, 3), (2, 3, 5)]
    assert summary == {
        "threshold": 60, "rows": 3, "ends": [[2, 0], [4, 2]],
        "max_abs_horizontal_offset_px": 1, "rows_outside_band": 0,
    }
    with pytest.raises(ValueError, match="no continuous band"):
        measure_band(rows, 20)


def test_correction_remains_a_partial_development_example():
    record = json.loads((DATA / "correction.json").read_text(encoding="utf-8"))
    registry = json.loads((DATA / "readings.json").read_text(encoding="utf-8"))
    candidate = next(c for c in registry["candidates"] if c["form_id"] == "G88-A-11")
    for key in ("form_id", "rect_xyxy", "crop_sha256"):
        assert record[key] == candidate[key]
    assert record["family_id"] == registry["family_id"]
    assert record["accepted_for_atlas"] is False
    assert record["ash_state"] is None
    assert record["independent_readings_used"] == 0
    assert [r["threshold"] for r in record["threshold_runs"]] == list(range(50, 101, 10))
    run = record["threshold_runs"][1]
    assert run["ends"] == [[14.5, 37], [19, 119]]
    crop = Crop(*candidate["rect_xyxy"])
    original = record["illustration"]["full_image_ends"]
    assert [crop.translate(p, inverse=True) for p in original] == run["ends"]
    for row, left, right in record["illustration"]["samples"]:
        x = 14.5 + (row - 37) * 4.5 / 82
        assert left - 0.5 <= x <= right + 0.5


def test_public_replay_and_rejection_of_changed_inputs(tmp_path):
    record = json.loads((DATA / "correction.json").read_text(encoding="utf-8"))
    assert replay_correction() == record["threshold_runs"]
    registry = json.loads((DATA / "readings.json").read_text(encoding="utf-8"))
    candidate = next(c for c in registry["candidates"] if c["form_id"] == "G88-A-11")
    rows = correction_input(record)
    path = tmp_path / record["input"]["file"]
    path.write_bytes((DATA / path.name).read_bytes() + b"0")
    with pytest.raises(ValueError, match="digest mismatch"):
        correction_input(record, tmp_path)
    record["threshold_runs"][1]["ends"][1][0] = 14.5
    with pytest.raises(ValueError, match="replay mismatch"):
        verify_correction(rows, candidate, record)


def test_band_does_not_bridge_a_gap_or_disjoint_intervals():
    dark = [0, 0, 0, 765, 765, 765]
    light = [765] * 6
    other = list(reversed(dark))
    for rows in ([dark, dark, light, dark, dark], [dark, dark, other, other]):
        summary, _ = measure_band(rows, 60)
        assert summary["ends"] == [[1, 0], [1, 1]]


def test_fraction_check_is_portable_and_rejects_changed_reference(tmp_path):
    for name in ("G88-A-11-rgb-sums.csv", "correction.json", "verify_correction.py"):
        shutil.copyfile(DATA / name, tmp_path / name)
    command = [sys.executable, "-I", "-S", "verify_correction.py"]
    result = subprocess.run(command, cwd=tmp_path, capture_output=True, text=True, check=True)
    assert "317/164 px" in result.stdout
    reference = tmp_path / "correction.json"
    record = json.loads(reference.read_text(encoding="utf-8"))
    record["threshold_runs"][1]["max_abs_horizontal_offset_px"] = 0
    reference.write_text(json.dumps(record), encoding="utf-8")
    changed = subprocess.run(command, cwd=tmp_path, capture_output=True, text=True)
    assert changed.returncode != 0
    assert "result mismatch at threshold 60" in changed.stderr


def test_history_replay_and_rejection_of_changed_input(tmp_path):
    for name in ("verify_history.py", "history.json", "runesdb.csv", "identities.csv"):
        shutil.copyfile(DATA / name, tmp_path / name)
    command = [sys.executable, "-I", "-S", "verify_history.py"]
    result = subprocess.run(command, cwd=tmp_path, capture_output=True, text=True, check=True)
    assert result.stdout.count("scale checks passed") == 2
    assert "32.394487" in result.stdout and "36.253838" in result.stdout
    path = tmp_path / "history.json"
    altered = json.loads(path.read_text(encoding="utf-8"))
    altered["museum"]["samples"][0][0][0] += 1
    path.write_text(json.dumps(altered), encoding="utf-8")
    rejected = subprocess.run(command, cwd=tmp_path, capture_output=True, text=True)
    assert rejected.returncode != 0 and "digest mismatch" in rejected.stderr


def test_uniform_scale_and_resolution_are_distinct():
    import runpy
    from fractions import Fraction

    history = runpy.run_path(str(DATA / "verify_history.py"))
    normalize = history["normalized"]
    points = [(0, 0), (3, 7), (1, 1)]
    assert normalize(points) == normalize([(2*x+3, 2*y-5) for x, y in points])
    assert normalize(points) != normalize([(2*x, y) for x, y in points])
    rounded = [(round(Fraction(x, 4)), round(Fraction(y, 4))) for x, y in points]
    assert rounded[0] == rounded[2] and normalize(points) != normalize(rounded)
    with pytest.raises(ValueError, match="zero span"):
        normalize([(1, 1), (1, 1)])
    for row in ([0]*9, [255]*9, [255, 1, 255, 1, 255, 255, 255, 255, 255]):
        assert history["midpoint"](row, 10, 5, 128) is None


def test_machine_landmarks_preserve_dissent_and_scale():
    from tools.runic.compare_machine import MATCHES, acute, compare, load_cases, scale_test

    registry = json.loads((DATA / "readings.json").read_bytes())
    cases = load_cases(registry)
    assert len(cases) == 6
    matched = [p for key in MATCHES for p in compare(cases, key).values()]
    assert len(matched) == 15 and all(p["overlap"] for p in matched)
    assert compare(cases, "11")["top"]["distance_px"] == 6
    assert [acute(cases[r, "07"], i) for i, r in enumerate("AB")] == [37.431205, 37.744083]
    for (r, form), case in cases.items():
        result = scale_test(case)
        losses = result["merged_after_rounding"]
        assert losses["1/16"] == ({"A": 1, "B": 2}[r] if form == "01" else 0)
        assert losses["1/1000"] == result["distinct_endpoints"] - 1
    registry["readings"][1]["reader_id"] = registry["readings"][0]["reader_id"]
    with pytest.raises(ValueError, match="duplicate reader"):
        load_cases(registry)


def test_machine_export_matches_diagram_and_rejects_missing_evidence(tmp_path):
    from tools.runic.compare_machine import check_case, load_cases

    registry = json.loads((DATA / "readings.json").read_bytes())
    (tmp_path / "A.json").write_bytes(b"{}")
    with pytest.raises(ValueError, match="digest mismatch"):
        load_cases(registry, tmp_path)
    data = json.loads((DATA / "machine.json").read_bytes())
    diagram = ET.parse(DATA / "machine.svg")
    for r in "AB":
        for c in data[r]["cases"]:
            group = diagram.find(f".//*[@id='{r}-{c['form_id']}']")
            lines = group.findall("{http://www.w3.org/2000/svg}line")
            for line, s in zip(lines, c["geometry"]["segments"], strict=True):
                assert [int(line.get(a)) for a in ("x1", "y1", "x2", "y2")] == sum(s["ends"], [])
    assert data["B"]["cases"][0]["geometry"]["gaps"][0]["ends"] == [[82, 71], [86, 68]]
    case = data["A"]["cases"][1]
    assert case["geometry"]["contacts"][0]["alternatives"] == ["crossing", "junction"]
    case["support"].pop()
    item = next(c for c in registry["candidates"] if c["form_id"] == case["form_id"])
    with pytest.raises(ValueError, match="unmatched support"):
        check_case(case, item, registry["candidate_image"]["listed_pixels"])


def test_stage_2():
    from tools.runic.reconcile import full_frame, replay

    registry = json.loads((DATA / "readings.json").read_bytes())
    atlas, cases, records, _ = replay(registry)
    exports = json.loads(json.dumps(full_frame(registry, records)))
    assert len(exports) == len(cases) == len(records) == 28
    assert len({e["output"] for e in exports}) == len(exports)
    assert not atlas["approved_forms"]
    items = {item["form_id"]: item for screen in registry["followup"]["batches"].values()
             for item in screen["candidates"]}
    for edit in exports:
        label, form_id, frame = edit["input"].split("/")
        assert frame == "crop" and edit["output"] == f"{label}/{form_id}/image"
        crop = Crop(*items[form_id]["rect_xyxy"])
        assert edit["offset_px"] == [crop.left, crop.top]
        assert edit["inverse_offset_px"] == [-crop.left, -crop.top]
        record = edit["record"]
        record["geometry"] = crop.transform(record["geometry"], inverse=True)
        original = records[label, form_id[-2:]]
        if label == "F" and form_id[-2:] in {"23", "24"}:
            assert 0 < edit["max_round_trip_error_px"] < 1e-12
            actual = record["geometry"]["contacts"][-1]
            expected = original["geometry"]["contacts"][-1]
            assert actual["point"] == pytest.approx(expected["point"], abs=1e-12)
            actual["point"] = expected["point"]
        else:
            assert edit["max_round_trip_error_px"] == 0
        assert record == original
    assert records["C", "10"]["geometry"]["gaps"][0]["ends"] == [[60, 125], None]
    assert records["D", "10"]["geometry"]["gaps"] == []
    for label in "ABCD":
        contact = records[label, "07"]["geometry"]["contacts"][0]
        assert set(contact["alternatives"]) == {"junction", "crossing"}
    for label in "CD":
        choices = {"junction", "crossing"} if label == "C" else {"junction"}
        assert [set(c["alternatives"]) for c in records[label, "09"]["geometry"]["contacts"]] == [choices]*2


def test_phase_audit_grid_offset_and_gap_loss():
    from tools.runic.reconcile import phase_audit, replay

    def audit(*vertices):
        return phase_audit(dict(enumerate((v, 0) for v in vertices)))

    assert audit((0, 0), (4, 0))["phases"]["4"]["collision"] == "0"
    pair = audit((0, 0), (3, 3))
    assert pair["phases"]["4"] == {"collision": "1/16", "expected_distinct": "31/16"}
    assert pair == audit((-1, 7), (-1, 7), (2, 10))
    for bad in [((0, 0), (0, 0)), ((1.5, 1), (1, 2))]:
        with pytest.raises(ValueError, match="integer"):
            audit(*bad)
    _, cases, _, _ = replay(json.loads((DATA / "readings.json").read_bytes()))
    results = {r+f: phase_audit(points) for (r, f), points in cases.items()}
    assert results["A01"]["phases"]["8"]["collision"] == "3/32"
    assert results["B01"]["phases"]["8"]["expected_distinct"] == "19/2"
    assert results["C01"]["phases"]["4"]["collision"] == "1/16"
    assert results["C20"]["phases"]["8"]["collision"] == "41/64"
    assert results["D01"]["phases"]["8"]["collision"] == "0"


def test_probe_counts_and_digests():
    from tools.runic.reconcile import probes, replay

    registry = json.loads((DATA / "readings.json").read_bytes())
    _, _, records, counts = replay(registry)
    assert counts["01-row69"] == counts["01-row70"] == [0]*6
    assert counts["07-A"] == [66, 72, 75, 77, 79, 79]
    assert counts["07-B"] == [78, 79, 80, 80, 80, 80]
    assert counts["11-A"] == counts["11-B"] == [140]*6
    coords = probes(records)
    assert sum(p == q for p, q in zip(coords["11-A"], coords["11-B"], strict=True)) == 32
    for field in ("atlas_sha256", "probes_sha256"):
        changed = dict(registry, followup=dict(registry["followup"], **{field: "0"*64}))
        with pytest.raises(ValueError, match="digest mismatch"):
            replay(changed)


def test_phase_fractions_by_exact_breakpoint_integration():
    from fractions import Fraction
    from itertools import pairwise
    from tools.runic.reconcile import phase_audit, replay

    _, cases, _, _ = replay(json.loads((DATA / "readings.json").read_bytes()))
    for points in cases.values():
        vertices = {p for p, _ in points.values()}
        audit = phase_audit(points)
        for denominator, result in audit["phases"].items():
            q = int(denominator)
            axes = [sorted({0, q} | {-p[i] % q for p in vertices}) for i in range(2)]
            lost = distinct = 0
            for a, b in pairwise(axes[0]):
                for c, d in pairwise(axes[1]):
                    # Integrate each constant rectangle at its midpoint.
                    count = len({((2*x+a+b)//(2*q), (2*y+c+d)//(2*q)) for x, y in vertices})
                    area = Fraction((b-a)*(d-c), q*q)
                    lost += (count < len(vertices))*area
                    distinct += count*area
            assert str(lost) == result["collision"]
            assert str(distinct) == result["expected_distinct"]


def test_landmarks_and_all_straight_segments():
    from tools.runic.compare_machine import MATCHES, compare, scale_test
    from tools.runic.reconcile import phase_audit, replay

    registry = json.loads((DATA / "readings.json").read_bytes())
    atlas, cases, records, _ = replay(registry)
    matches = {"AB": MATCHES, **atlas["landmarks"]}
    rows = [row for labels, forms in matches.items() for form in forms
            for row in compare(cases, form, labels, forms).values()]
    assert len(rows) == 82 and all(row["overlap"] for row in rows)
    assert max(row["distance_px"] for row in rows) == 8.602325
    assert records["E", "17"]["geometry"] == records["F", "17"]["geometry"]
    for reader, lower in [("E", 14), ("F", 13)]:
        audit = phase_audit(cases[reader, "17"])
        assert audit["min_separation_px"] == 21
        assert audit["separation_lower_bound_px"] == lower
        assert audit["phases"]["32"]["collision"] == "3/16"
    diagram = ET.parse(DATA / "reconciliation.svg")
    total = 0
    for (label, form), case in records.items():
        assert scale_test(cases[label, form])["distinct_endpoints"] >= 2
        group = diagram.find(f".//*[@id='{label}-{case['form_id']}']")
        lines = group.findall("{http://www.w3.org/2000/svg}line")
        for line, segment in zip(lines, case["geometry"]["segments"], strict=True):
            assert [int(line.get(k)) for k in ("x1", "y1", "x2", "y2")] == sum(segment["ends"], [])
            total += 1
    assert total == 143
