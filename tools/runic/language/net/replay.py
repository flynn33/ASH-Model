"""Compile the pinned native ASH-Net components and replay disposable Q9 fixtures."""
import argparse
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from ash_model import bits, code
from ...applications.notation import Staff, draw, transformed
from ...geometry.release import table

REVISION = "eef17dc023732c8897193345d1c3e89f56a3a21f"
PINS = {
    "AssociativeNetwork.swift": "de70e6f75a888ccc87ca046f4e516764f42f92763a22e2bb6bee8c1c08af700a",
    "Geometry.swift": "0d399127ec26360edc12a30189f492d9d99433b303f2052acf9afa1a012098d6",
    "MemoryRecord.swift": "7083bd421e05af1ced8eeae61cd242e20de8fce2bb9598c1b35460f674995f88",
    "PrototypeBrain.swift": "dd3665844fb8b2eb82d3a4cf79d428a85af10363b9a898b7b8c775da6c2d73bf",
    "VaultStore.swift": "ae29c6d3ca29dc5dfcad2c5b2b51038c25855ed42f33d4732e15529db13837f6",
}


def compile_probe(upstream, work):
    sources = []
    for name, digest in PINS.items():
        data = (upstream / "Sources/ASHPrototype" / name).read_bytes()
        if sha256(data).hexdigest() != digest:
            raise ValueError(f"Expected {name} at ASH-Net {REVISION}")
        if sys.platform == "linux" and name == "VaultStore.swift":
            data = data.replace(b"import Darwin\n", b"import Glibc\n", 1)
        sources.append(work / name)
        sources[-1].write_bytes(data)
    binary = work / "probe"
    harness = Path(__file__).with_name("ASHNetProbe.swift")
    subprocess.run(["swiftc", "-swift-version", "6", *sources, harness, "-o", binary], check=True)
    return binary


def fixtures():
    """Eight states in each of the first two even orbits, ordered by integer value."""
    states = [s for s in map(bits.int_to_bits, range(512)) if bits.is_integrity_valid(s)]
    anchors = sorted({code.coset_representative(s) for s in states})[:2]
    for anchor in anchors:
        for word in code.orbit(anchor)[:8]:
            decoded = Staff.parse(transformed(draw(word))).word
            if decoded != word or code.coset_representative(decoded) != anchor:
                raise ValueError("staff readback changed address")
            yield dict(direct=bits.bits_to_int(word), staff=bits.bits_to_int(decoded),
                       orbit=bits.bits_to_int(anchor))


def run(upstream):
    catalog = list(fixtures())
    addresses, events, summary = [], [], {}
    with TemporaryDirectory(prefix="arg30-net-") as location:
        work = Path(location)
        binary = compile_probe(upstream, work)
        for arm in ("direct", "staff", "orbit"):
            inputs = [dict(id=f"case{i:02}", vertex=row[arm], source=f"synthetic/{i:02}")
                      for i, row in enumerate(catalog)]
            file = work / f"{arm}.json"
            file.write_text(json.dumps(inputs), encoding="utf-8")
            counts = defaultdict(int)
            for step in ("seed", "reopen", "confirm"):
                raw = subprocess.check_output([binary, file, work / arm, step])
                result = json.loads(raw)
                for row in result["addresses"]:
                    payload = row["vertex"]
                    packed = bytes(row["packed"])
                    # Version 1, depth 1, a 9-bit vertex in the high bits, then empty suffix.
                    if packed != bytes([1, 1, payload >> 1, (payload & 1) << 7, 255]):
                        raise ValueError("unexpected packed address")
                    addresses.append(dict(arm=arm, id=row["id"], source=row["source"],
                                          vertex=payload, context=row["context"], packed=packed.hex(),
                                          occupants=" ".join(row["occupants"])))
                for row in result["observations"]:
                    counts[row["stage"]] += len(row["hits"])
                    events.append(dict(arm=arm, process=step, stage=row["stage"], cue=row["query"],
                                       qualified=row["supportedTargets"], origins=" ".join(row["origins"]),
                                       ids=" ".join(row["hits"]), sources=" ".join(row["sources"])))
            saved = [r for r in addresses if r["arm"] == arm]
            tested = [r for r in events if r["arm"] == arm]
            unsupported = [r for r in tested if r["cue"] == "unseen999"]
            size = 2 if arm == "orbit" else 16
            if (len(saved) != 16 or len(tested) != 7*(size+1) or len(unsupported) != 7
                    or any(r["ids"] for r in unsupported)):
                raise ValueError(f"incomplete controls for {arm}")
            summary[arm] = dict(records=len(saved), distinct_cues=size, returned_ids=dict(counts),
                                unsupported_empty=len(unsupported), occupants_per_address=16//size,
                                reopened_by_id=len(saved), wrong_context_empty=len(saved),
                                absent_id_empty=len(saved))
    for logs in (addresses, events):
        if [r for r in logs if r["arm"] == "direct"] != [
                dict(r, arm="direct") for r in logs if r["arm"] == "staff"]:
            raise ValueError("geometric and direct arms disagree")
    report = dict(revision=REVISION, upstream_sha256=PINS, transport="native Swift",
                  processes=9, vaults=3, arms=summary)
    return {"net-addresses.csv": table(addresses), "net-cases.csv": table(events),
            "net-summary.json": json.dumps(report, sort_keys=True, indent=2) + "\n"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("upstream", type=Path, help="ASH-Net source tree at " + REVISION)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", type=Path)
    mode.add_argument("--rebuild", type=Path)
    args = parser.parse_args()
    if args.rebuild and args.rebuild.exists():
        parser.error("rebuild requires a fresh directory")
    outputs = run(args.upstream)
    if args.check:
        for name, data in outputs.items():
            if (args.check / name).read_bytes() != data.encode():
                raise SystemExit(f"native ASH-Net replay differs for {name}")
    else:
        args.rebuild.mkdir(parents=True)
        for name, data in outputs.items():
            (args.rebuild / name).write_bytes(data.encode())
    print("Native ASH-Net probe passed across three isolated vaults and nine processes.")


if __name__ == "__main__":
    main()
