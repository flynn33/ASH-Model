"""Shared reproducible release workflow for the corrected geometry studies."""
import argparse
import csv
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
STUDIES = ROOT / "docs/ash-runic-geometry/studies"
MODULES = {21: ["arg21"], 22: ["arg22", "paths"], 23: ["arg23", "recover"],
           24: ["arg24"], 25: ["arg25", "challenge", "verify25"]}


def encode(data):
    return json.dumps(data, ensure_ascii=False, default=str, separators=(",", ":"),
                      allow_nan=False) + "\n"


def table(rows):
    rows = list(rows)
    buf = StringIO()
    writer = csv.DictWriter(buf, fieldnames=rows[0], lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue()


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def verify(n):
    directory = STUDIES / f"ARG-{n}"
    pins = json.loads((directory / "inputs.json").read_bytes())
    for name, expected in pins.items():
        if digest(ROOT / name) != expected:
            raise ValueError(f"changed input: {name}")
    return pins


def release(n, build):
    pins = verify(n)
    source = STUDIES / f"ARG-{n}"
    files = {p: (source / p).read_text(encoding="utf8") for p in ("protocol.md", "inputs.json")}
    files.update(build())
    paths = [ROOT / f"tests/runic/test_arg{n}.py", Path(__file__)]
    for phase in (21, 22, 23, 24, 25):
        if phase == n or phase == 21 or (n >= 24 and phase in (23, 24)):
            paths += [path for m in MODULES[phase] if (path := Path(__file__).with_name(m+".py")).exists()]
    pins.update({p.relative_to(ROOT).as_posix(): digest(p) for p in paths})
    pins.update({(source / filename).relative_to(ROOT).as_posix(): sha256(data.encode()).hexdigest()
                 for filename, data in files.items()})
    files["manifest.json"] = json.dumps(pins, indent=2, sort_keys=True) + "\n"
    return files


def cli(n, build):
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--rebuild", type=Path)
    args = parser.parse_args()
    target = args.rebuild or STUDIES / f"ARG-{n}"
    if args.rebuild and target.exists():
        parser.error("rebuild requires a fresh directory")
    files = release(n, build)
    if args.check:
        changed = set(files) ^ {p.name for p in target.iterdir()}
        changed.update(name for name, text in files.items()
                       if not (target/name).is_file() or (target/name).read_bytes() != text.encode())
        if changed:
            raise SystemExit(f"ARG-{n} release differs: {sorted(changed)}")
    else:
        target.mkdir(parents=True)
        for name, text in files.items():
            (target/name).write_bytes(text.encode())
    print(f"ARG-{n} · {len(files)} files · {target}")
