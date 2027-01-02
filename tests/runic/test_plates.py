"""Printed 07 sensitivity checks. No photographs or network access required."""
import json
import math
import runpy
import shutil
import subprocess
import sys
from itertools import product

import pytest

from tools.runic.arg01 import DATA

SCRIPT = runpy.run_path(str(DATA / "verify_plates.py"))
ANGLES = SCRIPT["angles"]
SAMPLES = json.loads((DATA / "plate-samples.json").read_bytes())["samples"]


def test_plate_replay_and_changed_inputs(tmp_path):
    for name in ("verify_history.py", "verify_plates.py", "history.json", "plate-samples.json"):
        shutil.copyfile(DATA / name, tmp_path / name)
    command = [sys.executable, "-I", "-S", "verify_plates.py"]
    run = subprocess.run(command, cwd=tmp_path, capture_output=True, text=True, check=True)
    result = json.loads(run.stdout)
    assert result["Kylver"]["nominal_deg"] == 32.394487
    assert result["Grumpan"]["nominal_deg"] == 50.993085
    assert result["Grumpan_minus_Kylver"] == {
        "nominal_deg": 18.598598, "range_deg": [17.708106, 19.613914], "usable_of_27": 27,
    }
    table = tmp_path / "plate-samples.json"
    with pytest.raises(ValueError, match="Grumpan JPEG mismatch"):
        SCRIPT["sample"]("Grumpan", table)
    table.write_bytes(table.read_bytes() + b" ")
    run = subprocess.run(command, cwd=tmp_path, capture_output=True, text=True)
    assert run.returncode != 0 and "digest mismatch" in run.stderr


def test_cross_section_angles_by_determinant():
    angles = ANGLES("Grumpan", SAMPLES)
    for t, top, bottom in product((64, 128, 192), (-1, 0, 1), (-1, 0, 1)):
        xs = []
        for center, block, shift in zip((224, 239, 241, 221), SAMPLES, (top, bottom)*2):
            dark = [x for x, pixel in enumerate(block[1 + shift], center - 4) if pixel <= t]
            xs.append(sum(dark) / len(dark))
        u, v, h = xs[1] - xs[0], xs[3] - xs[2], 36 + bottom - top
        angle = math.degrees(math.atan2(abs((u - v) * h), abs(u*v + h*h)))
        assert angles[t, top, bottom] == pytest.approx(angle, abs=1e-12)


def test_missing_settings_never_pair_by_position():
    rows = json.loads(json.dumps(SAMPLES))
    rows[0][1] = [255] * 9
    subset = ANGLES("Grumpan", rows)
    assert len(subset) == 18
    full = ANGLES("Grumpan", SAMPLES)
    result = SCRIPT["compare"](full, subset)["Grumpan_minus_Kylver"]
    assert result == {"nominal_deg": None, "range_deg": [0, 0], "usable_of_27": 18}
    assert SCRIPT["compare"](full, {})["Grumpan_minus_Kylver"]["range_deg"] is None
    rows[0][1][3] = True
    with pytest.raises(ValueError, match="invalid cross sections"):
        ANGLES("Grumpan", rows)
