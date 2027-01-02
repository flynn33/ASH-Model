"""Reproduce and verify the constructed controls. No historical state assignment."""
import argparse
import csv
from hashlib import sha256
import io
import json
from pathlib import Path

from . import arg02, arg03, arg04, arg05, arg08, arg09, arg10, arg11, arg12, arg13, arg14

ROOT = arg03.ROOT
BASE = arg02.CONTROLS
SEAL = "8e5a7177fa9b67b7a8433dacd29eccc4245b43bb"
FROZEN = {
    BASE/"protocol.md": "20c814a25a2a0fe28b70897398c1a65ee473ff53a9defc8137fca39e9b6203bd",
    BASE/"masks.json": "ef7909dc3c659a886cc5a56eba037f9cdbbf7552c7259804bc3d57c84a55d277",
    BASE/"forecasts.json": "6536d3d381cbf69fafc06d75275fd5155543357c2861aac9139a621d3fca2497",
    BASE/"events.json": "bd510746ffa811d1b2a1b23a413d917d679195b02498debdbb9b527b6be33948",
    # Post-seal validation fixes affect empty iterators only. See the replay note.
    ROOT/"tools/runic/arg02.py": "04caba916cb64c4bc00070cdb842fc060a4d6c98d49ea1548d91346b7c090434",
    ROOT/"tools/runic/arg14.py": "c9bf52984ac835d8393ce5b46624840365d6a9b632f16824d137cc9d16de77cb",
}


def sha(path):
    return sha256(path.read_bytes()).hexdigest()


def table(rows):
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({k: json.dumps(v, separators=(",", ":")) if isinstance(v, (dict, list, tuple))
                         else v for k, v in row.items()})
    return out.getvalue().encode()


def check_pins():
    for path, expected in FROZEN.items():
        if sha(path) != expected:
            raise ValueError(f"registered input changed: {path.name}")


def outputs():
    check_pins()
    source = arg02.audit()
    details = arg03.audit(**source)
    comparison = arg04.compare(**source, trace=True)
    counts = comparison.pop("counts_by_permutation")
    comparison["eligible"] = [[p["left"], p["right"]] for p in comparison["eligible"]]
    construction = arg05.audit()
    ids = source["slots"]
    groups = arg08.analyze([ids[:8], ids[8:16], ids[16:]], {s["identity"]: s["state"] for s in details["states"]})
    events = arg14.read("events")
    for case, (name, lines) in zip(events, arg02.controls().items(), strict=True):
        indices = [arg02.TIPS.index(q)+1 for p, q in lines]
        if case["form"] != name or case["segments"] != {f"ray{i}": i if i < 8 else None for i in indices}:
            raise ValueError("event record differs from drawing")
    incidence = arg09.analyze(events, "491e69e22f6c0260b607f7fa7a1ff610382ef05f207359e8ffb2aaedfc3f1ed1")
    projections = arg12.audit()
    graphs = arg13.audit()
    summary = dict(scope="constructed rehearsal only", protocol=arg14.PROTOCOL, seal=SEAL,
                   inventory=details["counts"], comparison=comparison, construction=construction["totals"],
                   groups=groups, incidence=incidence["pooled"], operators=arg10.audit(), labels=arg11.audit(),
                   projections={name: {k: v for k, v in model.items() if k != "cases"}
                                for name, model in projections.items()},
                   graph_fits=graphs["counts"], reconstruction=arg14.replay())
    return {"results.json": arg14.dump(summary), "states.csv": table(details["states"]),
            "pairs.csv": table(details["pairs"]), "permutation-counts.json": (json.dumps(counts)+"\n").encode(),
            "overlays.csv": table(construction["overlays"]), "paths.csv": table(construction["paths"]),
            "damage.csv": table(construction["damage"]), "incidence.json": arg14.dump(incidence),
            "fits.json": arg14.dump(projections), "embeddings.json": arg14.dump(graphs)}


def manifest():
    files = [ROOT/"docs/ash-runic-geometry/baseline.json",
             ROOT/"data/ash-state-reference.csv", ROOT/"data/codewords.csv", ROOT/"pyproject.toml", ROOT/"requirements-test.txt",
             BASE.parent/"finite-controls.md", ROOT/"tools/runic/contact_graph.py"]
    files += list((ROOT/"src/ash_model").glob("*.py"))
    files += [p for p in BASE.iterdir() if p.suffix in {".csv", ".json", ".md"} and p.name != "manifest.json"]
    for n in range(2, 15):
        files.extend([ROOT/f"tools/runic/arg{n:02}.py", ROOT/f"tests/runic/test_arg{n:02}.py"])
    return dict(scope="synthetic only", protocol=arg14.PROTOCOL, seal=SEAL,
                sha256={p.relative_to(ROOT).as_posix(): sha(p) for p in sorted(files)})


def check(output_dir=BASE):
    if (output_dir/"manifest.json").read_bytes() != arg14.dump(manifest()):
        raise ValueError("control manifest differs")
    for name, content in outputs().items():
        if (output_dir/name).read_bytes() != content:
            raise ValueError(f"control output differs: {name}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--check", action="store_true")
    group.add_argument("--rebuild", type=Path, metavar="NEW_DIRECTORY")
    args = parser.parse_args()
    if args.check:
        check()
        print("Verified control manifest and all ten generated tables")
    else:
        regenerated = outputs()
        args.rebuild.mkdir(exist_ok=False)
        for name, content in regenerated.items():
            (args.rebuild/name).write_bytes(content)
        print("Rebuilt", len(regenerated), "tables in", args.rebuild)
