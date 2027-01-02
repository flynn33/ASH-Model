"""Replay the stage-one development comparisons without measuring new targets."""
from collections import Counter
import csv
import json
from shutil import copyfile

import pytest

from tools.runic import arg16


def splits():
    with (arg16.DATA / "splits.csv").open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def test_stage_1():
    rows = arg16.audit()
    assert arg16.OUTPUT.read_bytes() == arg16.export(rows).encode()
    assert Counter((r["left_identity"], r["right_identity"], r["joint"]) for r in rows) == {
        ("EF-G", "EF-G", "separated"): 4, ("EF-G", "EF-G", "unresolved"): 12,
        ("EF-T", "EF-T", "separated"): 6, ("EF-T", "EF-T", "unresolved"): 2,
        ("EF-O", "EF-D", "unresolved"): 8,
    }
    assert Counter(r["identity_match"] for r in rows) == {"same": 24, "different": 8}
    assert all((r["left_family"], r["right_family"]) == ("STONE-G88", "DIE-260") for r in rows)
    assert Counter((r["joint"], r["right_gaps"] > 0) for r in rows if r["identity_match"] == "same") == {
        ("separated", True): 8, ("separated", False): 2, ("unresolved", True): 14,
    }
    assert {r["right_reading"] for r in rows if not r["right_gaps"]} == {"H/VG207-R-17"}
    assert all(r["right_status"] == "uncertain" for r in rows)
    assert {r["right_packet"] for r in rows} == {"grumpan.json", "lundberg.json"}

    # Independently recover the original comparison keys and all three decisions.
    groups = json.loads((arg16.DATA / "bounds.json").read_bytes())["comparisons"]
    original = {(g, k): v for g, pairs in groups.items() if g.startswith("objects_")
                for k, v in pairs.items()}
    recovered = {(r["comparison"], r["left_reading"] + " | " + r["right_reading"]):
                 {key: r[key] for key in ("direction", "hull", "joint")} for r in rows}
    assert len(recovered) == len(rows)
    assert recovered == original


def test_reject_position_24_identity_swap():
    catalogue = arg16.Catalogue.load()
    slots = {r["form_id"]: r for r in catalogue.forms}
    a, b = slots["G88-A-24"], slots["VG207-R-24"]
    for field in ("identity_id", "transliteration", "token"):
        a[field], b[field] = b[field], a[field]
    with pytest.raises(ValueError):
        arg16.inventory(catalogue, splits())


def test_reject_shared_die_across_roles_and_misattributed_copy():
    rows = splits()
    derived = next(r for r in rows if r["source_id"] == "RUNOR-NA10")
    derived["role"] = "development"
    with pytest.raises(ValueError, match="split family|allocation"):
        arg16.inventory(arg16.Catalogue.load(), rows)
    derived.update(role="reserved", derived_from="none")
    with pytest.raises(ValueError, match="split provenance"):
        arg16.inventory(arg16.Catalogue.load(), rows)


def test_reject_revised_comparisons(tmp_path):
    for name in ("sources.csv", "identities.csv", "catalogue.sha256", "splits.csv"):
        copyfile(arg16.DATA / name, tmp_path / name)
    altered = json.loads((arg16.DATA / "bounds.json").read_bytes())
    altered["comparisons"]["objects_17"].popitem()
    (tmp_path / "bounds.json").write_text(json.dumps(altered), encoding="utf-8")
    with pytest.raises(ValueError, match="comparisons changed"):
        arg16.audit(tmp_path)
