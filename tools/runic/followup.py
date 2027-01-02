"""Release inventory for the first ARG-15 to ARG-19 evidence package."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs/ash-runic-geometry"
STUDIES = DOCS / "studies"
MANIFEST = STUDIES / "followup-manifest.json"


def manifest():
    files = {ROOT/"requirements-test.txt", ROOT/"pyproject.toml", DOCS/"baseline.json",
             STUDIES/"controls/fits.json", STUDIES/"ARG-01/contact-followup.md"}
    for phase in range(15, 20):
        files.add(DOCS/f"plans/ARG-{phase}.md")
        files.add(ROOT/f"tests/runic/test_arg{phase}.py")
        files.update(p for p in (STUDIES/f"ARG-{phase}").iterdir()
                     if p.suffix in {".md", ".json", ".csv", ".svg"})
    files.update((ROOT/"tools/runic").glob("*.py"))
    files.update((ROOT/"src/ash_model").glob("*.py"))
    for pattern in ("*.json", "*.csv", "catalogue.sha256"):
        files.update((STUDIES/"ARG-01").glob(pattern))
    return {
        "date": "2027-01-02",
        "scope": "ARG-15 and ARG-18 registered controls, ARG-16 identity audit, "
                 "ARG-17 and ARG-19 constructed checks, ARG-01 source review",
        "approved_plans": "8c897050c237339c73e3c54a46b340c66674cee2",
        "protocols": "6cee21ff16160f94ebd3b95b20ce0ca49d346454",
        "sha256": {p.relative_to(ROOT).as_posix(): sha256(p.read_bytes()).hexdigest()
                   for p in sorted(files)}}


def verify(path=MANIFEST):
    if json.loads(path.read_text(encoding="utf-8")) != manifest():
        raise ValueError("follow-up release manifest differs")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    if parser.parse_args().check:
        verify()
        print("Verified runic follow-up files")
    else:
        print(json.dumps(manifest(), indent=2))
