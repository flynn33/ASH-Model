"""ARG-27–31 replay. Read published evidence, build only in disposable directories."""
import argparse
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from ..geometry.release import ROOT, STUDIES, digest
from . import execution, memory, projection
from .ame import replay as ame
from .net import replay as net

DIRECTORY = STUDIES / "ARG-27-31"
SOURCE = Path(__file__).resolve().parent


def fingerprints():
    paths = [DIRECTORY / "protocol.md", DIRECTORY / "example.staff",
             DIRECTORY / "example.svg", DIRECTORY / "templates.svg", ROOT / "data/codewords.csv",
             ROOT / "requirements-test.lock", ROOT / "tools/runic/geometry/release.py"]
    for group in ("execution", "memory", "projection", "engines"):
        paths.extend(p for p in (DIRECTORY / group).iterdir() if p.suffix in {".csv", ".json"})
    paths.extend(p for p in SOURCE.rglob("*") if p.suffix in {".py", ".cpp", ".swift"})
    paths.extend(ROOT / f"tests/runic/test_arg{i}.py" for i in ("27_28", "29", "30", "31"))
    paths.extend(STUDIES.parent / "register/v1" / name for name in ("drawings.json", "occurrences.csv"))
    paths.extend(ROOT / f"src/ash_model/{name}.py" for name in ("adinkra", "bits", "branching", "code"))
    paths.extend(ROOT / f"tools/runic/{name}.py" for name in (
        "applications/common", "applications/notation", "applications/retrieval", "geometry/arg21",
        "geometry/arg24", "angles/sectors", "junction_order"))
    return {p.relative_to(ROOT).as_posix(): digest(p) for p in paths}


def verify_manifest():
    saved = json.loads((DIRECTORY / "manifest.json").read_bytes())
    found = fingerprints()
    changed = sorted(k for k in saved.keys() | found.keys() if saved.get(k) != found.get(k))
    if changed:
        raise ValueError(f"study fingerprints differ: {changed}")


def compare(group, files):
    for name, content in files.items():
        if (DIRECTORY / group / name).read_bytes() != content.encode():
            raise ValueError(f"replay differs at {group}/{name}")
    print(f"{group} matched {len(files)} published files")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", required=True)
    parser.add_argument("--ash-net", type=Path, help="ASH-Net source root at " + net.REVISION)
    parser.add_argument("--ame", type=Path, help="AME source root at " + ame.REVISION)
    args = parser.parse_args()
    verify_manifest()
    with TemporaryDirectory(prefix="arg27-31-") as temp:
        staff = Path(temp) / "staff"
        subprocess.run(["g++", "-std=c++20", "-O2", "-Wall", "-Wextra", "-Wpedantic", "-Werror",
                        SOURCE / "staff.cpp", "-o", staff], check=True)
        example = (DIRECTORY / "example.staff").read_bytes()
        result = subprocess.check_output([staff, "--trace"], input=example, text=False)
        if result.split() != execution.expected(36, [1, 2]).encode().split():
            raise ValueError("example trace changed")
        compare("execution", execution.run(staff))
        compare("memory", memory.run())
        compare("projection", projection.run())
        if args.ash_net:
            compare("engines", net.run(args.ash_net.resolve()))
        else:
            print("ASH-Net evidence verified by hash only. Supply --ash-net to execute Swift.")
        if args.ame:
            compare("engines", ame.run(args.ame.resolve(), DIRECTORY / "memory", staff))
        else:
            print("AME evidence verified by hash only. Supply --ame to execute C++ and Swift.")


if __name__ == "__main__":
    main()
