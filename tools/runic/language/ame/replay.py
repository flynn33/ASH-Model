"""ARG-30. Isolated recognition at the binary-tag boundary on both native implementations."""
from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from ash_model import code
from .. import execution
from ...geometry.release import table

REVISION = "0deebd82061947b55558c1fc186eedd633a9dd16"
WINDOWS = Path("plugins/*/2.4.6/plugin/source/Windows")
APPLE = Path("Native/Apple/Sources/AMECore/RecognitionEngine.swift")
PINS = {
    APPLE.as_posix(): "7816a276b80faf12624ff279aeac737f54457b960ef7155ee82154f0bf3fcec3",
    (WINDOWS / "AMEPattern/Recognition.hpp").as_posix():
        "6a39ccb6cd99bf613fa3b7530117518824bcd8d25f9052e3ec002f78ac016540",
    (WINDOWS / "AMEPattern/Recognition.cpp").as_posix():
        "13bdeee28b62b0d2186e975fb986211d5abc4d669702149f23accb7306aa9a7c",
}


def compile_probes(root, directory):
    # Resolve a single versioned source root and check both module files there.
    candidates = [p for p in root.glob(WINDOWS.as_posix()) if (p/"AMEPattern/Recognition.cpp").is_file()]
    if len(candidates) != 1:
        raise ValueError(f"expected one 2.4.6 recognition module at {REVISION}")
    windows = candidates[0]
    for name, digest in PINS.items():
        path = root/APPLE if name == APPLE.as_posix() else windows/Path(name).relative_to(WINDOWS)
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"expected {name} at {REVISION}")
    cpp, swift = directory / "cpp", directory / "swift"
    subprocess.run(["g++", "-std=c++20", "-O2", "-I", windows,
                    windows/"AMEPattern/Recognition.cpp",
                    Path(__file__).with_name("recognize.cpp"), "-o", cpp], check=True)
    subprocess.run(["swiftc", "-O", root/APPLE, Path(__file__).with_name("Probe.swift"),
                    "-o", swift], check=True)
    return cpp, swift


def native_results(exe, rows, keys):
    # Unique fixture suffixes force comparison of the parsed fields instead of string equality.
    inp = "".join(f"{r['kind']} {r['id']} {keys[r['id']]}.SessionEvent.#{r['id']}\n" for r in rows)
    output = subprocess.run([exe], input=inp, check=True, text=True, capture_output=True).stdout
    parsed = {}
    for line in output.splitlines():
        uid, *fields = line.split()
        parsed[uid] = [(f.split("=")[0], float(f.split("=")[1])) for f in fields]
    return parsed


def address_sets(rows, descriptor, staff):
    direct, geometry, orbit = {}, {}, {}
    for r in rows:
        uid = r["id"]
        d = descriptor[uid]
        family = ("loop", "fork", "rails").index(d["family"])
        values = (family, int(d["pattern"], 2))
        direct[uid] = ".".join(f"{v:08b}{v.bit_count()%2}" for v in values)
        geometry[uid] = r["key"]
        orbit[uid] = ".".join("".join(map(str, code.coset_representative(tuple(map(int, v)))))
                              for v in r["key"].split("."))
    words = sorted({word for key in geometry.values() for word in key.split(".")})
    read = execution.batch(staff, [f"state {execution.picture(int(w, 2), True)} finish" for w in words])
    if read != words or geometry != direct:
        raise ValueError("geometry and direct address paths disagree")
    return {"direct": direct, "staff": geometry, "orbit": orbit}


def run(root, directory, staff):
    def load(name):
        with (directory/name).open(encoding="utf8", newline="") as f:
            return list(csv.DictReader(f))
    rows = load("addresses.csv")
    desc = {d["id"]: d for d in load("memory-keys.csv")}
    arms = address_sets(rows, desc, staff)
    evidence, report = [], {}
    with TemporaryDirectory(prefix="arg30-ame-") as temp:
        cpp, swift = compile_probes(root, Path(temp))
        for rule in ("through", "joined"):
            records, queries = [[r for r in rows if r["rule"] == rule and r["kind"] == kind]
                                for kind in ("record", "query")]
            report[rule] = {}
            for arm, keys in arms.items():
                summary = Counter()
                def paired(order):
                    left = native_results(cpp, order + queries, keys)
                    right = native_results(swift, order + queries, keys)
                    if left != right or len(left) != len(queries):
                        raise ValueError("native scores, IDs or order disagree")
                    return left
                forward, reverse = paired(records), paired(records[::-1])
                for row in queries:
                    uid = row["id"]
                    truth = set(row["expected"].split())
                    hits = forward[uid]
                    if sorted(hits) != sorted(reverse[uid]):
                        raise ValueError("changed scores on reversing input order")
                    ids = [k for k, score in hits]
                    verified = {k for k in ids if (desc[k]["family"], desc[k]["incidence"]) ==
                                (desc[uid]["family"], desc[uid]["incidence"])}
                    if verified != truth:
                        raise ValueError(f"unexpected verified IDs for {arm} {uid}")
                    summary.update(queries=1, ids=len(ids), true_ids=len(truth),
                                   extra_ids=len(set(ids)-truth), exact=set(ids) == truth,
                                   empty_expected=not truth, unsupported_nonempty=not truth and bool(ids),
                                   ties=len(ids) > 1 and hits[0][1] == hits[1][1],
                                   first_changed=bool(hits) and hits[0] != reverse[uid][0],
                                   verified_exact=verified == truth)
                    evidence.append(dict(rule=rule, arm=arm, query=uid, key=keys[uid],
                                         expected=row["expected"], native=" ".join(ids),
                                         scores=" ".join(f"{score:g}" for _, score in hits),
                                         reversed_first=reverse[uid][0][0] if hits else "",
                                         verified=" ".join(sorted(verified))))
                report[rule][arm] = dict(summary)
    return {"ame-cases.csv": table(evidence), "ame-summary.json": json.dumps(
        dict(revision=REVISION, pins=PINS, arms=report), indent=2, sort_keys=True)+"\n"}
