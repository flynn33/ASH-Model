"""Include the branch and repository gates in Repository Signal's pytest job."""

import hashlib
import json
from pathlib import Path
import subprocess
import sys

import pytest

from tools.run_proof_suite import build_certificate


ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("command", [
    ("docs/ash-runic-geometry/verify_baseline.py",),
    ("docs/ash-physics-validation/scripts/check_sensitive_language.py", "."),
    ("docs/ash-physics-validation/scripts/check_claim_language.py", "."),
    ("docs/ash-physics-validation/scripts/run_repository_gate.py", "."),
    ("tools/validate_json_assets.py", "."),
    ("tools/audit_simulation_data.py",),
    ("tools/check_generated_outputs.py", ".", "--include-manuscript"),
])
def test_repository_check(command):
    subprocess.run([sys.executable, *command], cwd=ROOT, check=True)


def test_rebuilt_proof_matches_committed_certificate():
    actual = build_certificate()
    assert actual["all_checks_pass"]
    expected = ROOT / "proofs/computational-certificate.json"
    assert json.loads(json.dumps(actual)) == json.loads(expected.read_text(encoding="utf-8"))


def test_preprint_package_checksums():
    package = ROOT / "docs/ash-network/preprint-v0.1"
    entries = (package / "PACKAGE_SHA256SUMS.txt").read_text(encoding="utf-8").splitlines()
    assert entries
    for entry in entries:
        digest, path = entry.split("  ", 1)
        assert hashlib.sha256((package / path).read_bytes()).hexdigest() == digest, path


def test_signal_workflow_matches_reviewed_local_only_recipe():
    # Signal compares its full preview, including the indented empty line.
    # Recheck the target, branch guard and permissions before accepting a new digest.
    workflow = ROOT / ".github/workflows/repository-signal-ci-python-local-only-windows-x64.yml"
    assert hashlib.sha256(workflow.read_bytes()).hexdigest() == (
        "c220ac9fb62fe62f2d1ad764caa192b4965db33c30c5d65f8a6f1552fc815ed8"
    )
