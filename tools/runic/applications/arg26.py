"""Replay the four ARG-26 experiments separately from the ASH reference model."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

from ..geometry.release import ROOT, STUDIES, digest
from . import notation, operations, ranking, retrieval

DIRECTORY = STUDIES / "ARG-26"


def evidence():
    inputs = json.loads((DIRECTORY / "inputs.json").read_bytes())
    for path, expected in inputs.items():
        if digest(ROOT / path) != expected:
            raise ValueError(f"ARG-26 input changed: {path}")
    files = {}
    for experiment in (operations, notation, ranking, retrieval):
        outputs = experiment.run()
        if files.keys() & outputs.keys():
            raise ValueError("duplicate evidence name")
        files.update(outputs)
    sources = [*Path(__file__).parent.glob("*.py"), *(ROOT / "tests/runic").glob("test_arg26*.py"),
               DIRECTORY / "inputs.json"]
    manifest = {p.relative_to(ROOT).as_posix(): digest(p) for p in sources}
    for name, data in files.items():
        manifest[(DIRECTORY / name).relative_to(ROOT).as_posix()] = sha256(data.encode()).hexdigest()
    files["manifest.json"] = json.dumps(manifest, indent=2, sort_keys=True) + "\n"
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--check", action="store_true")
    modes.add_argument("--rebuild", type=Path, metavar="NEW_DIRECTORY")
    modes.add_argument("--time", action="store_true")
    args = parser.parse_args()
    if args.time:
        stopwatch = {}
        retrieval.run(stopwatch)
        print(json.dumps(dict(retrieval_seconds=stopwatch, ranking_seconds=ranking.benchmark()), indent=2))
        return
    if args.rebuild and args.rebuild.exists():
        parser.error("rebuild requires a fresh directory")
    files = evidence()
    if args.check:
        changed = [name for name, data in files.items()
                   if not (DIRECTORY / name).is_file() or (DIRECTORY / name).read_bytes() != data.encode()]
        if changed:
            raise SystemExit(f"ARG-26 differences: {sorted(changed)}")
        print(f"Verified {len(files)} ARG-26 evidence files")
    else:
        args.rebuild.mkdir(parents=True)
        for name, data in files.items():
            (args.rebuild / name).write_bytes(data.encode())
        print(f"Wrote {len(files)} ARG-26 evidence files to {args.rebuild}")


if __name__ == "__main__":
    main()
