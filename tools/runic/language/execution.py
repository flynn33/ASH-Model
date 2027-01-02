"""Conformance runner for the independent C++ geometric interpreter (ARG-27/28)."""
from collections import Counter
import csv
from functools import lru_cache
from itertools import product
import json
from pathlib import Path
import subprocess

from ash_model import bits, branching, code
from ..applications import notation
from ..geometry.release import STUDIES, table

REGISTER = STUDIES.parent / "register/v1"
VALID = [x for x in range(512) if x.bit_count() % 2 == 0]
MASKS = [bits.bits_to_int(code.encode(bits.int_to_bits(i, length=4))) for i in range(16)]


def numbers(lines):
    return " ".join(str(x) for line in lines for p in line for x in p)


@lru_cache(maxsize=1024)
def picture(word, pose=False):
    lines = notation.draw(bits.int_to_bits(word))
    return numbers(notation.transformed(lines) if pose else lines)


MESSAGES = [f"apply {picture(mask, True)}" for mask in MASKS]


def program(state, body=""):
    return f"state {picture(state)} {body} finish"


def commands(seq):
    return " ".join(MESSAGES[m] for m in seq)


def expected(state, seq):
    out = [f"{state:09b}"]
    for m in seq:
        state ^= MASKS[m]
        out.append(f"{m:04b}>{state:09b}")
    return " ".join(out)


def batch(exe, cases):
    result = subprocess.run([exe, "--batch"], input="\n".join(cases)+"\n", text=True,
                            check=True, capture_output=True)
    rows = result.stdout.splitlines()
    if len(rows) != len(cases):
        raise ValueError("wrong response count")
    return rows


def readback(exe, source):
    result = subprocess.run([exe], input=source, text=True, check=True, capture_output=True)
    lines = result.stdout.splitlines()
    if lines[0] != "state" or lines[-1] != "finish":
        raise ValueError("invalid rendering")
    points = [list(map(int, row.split())) for row in lines[1:-1]]
    return bits.bits_to_int(notation.Staff.parse([(p[:2], p[2:]) for p in points]).word)


def negative_cases():
    yield "odd", program(1)
    yield "noncode", program(0, f"apply {picture(3)}")
    yield "empty-body", program(0, "inverse end")
    yield "unbalanced", program(0, "repeat 2 " + MESSAGES[1])
    yield "zero", program(0, "repeat 0 " + MESSAGES[1] + " end")
    yield "unknown", program(0, "jump")
    yield "partial", program(0, MESSAGES[2] + " apply 0 0")
    yield "trailing", program(0) + " finish"
    yield "depth", program(0, "inverse "*17 + MESSAGES[1] + " end"*17)
    yield "size", program(0, "repeat 257 repeat 256 " + MESSAGES[1] + " end end")
    yield "integer", "state 1000001 0 11 0 finish"
    for label, lines in notation.malformed():
        yield label, f"state {numbers(lines)} finish"


def language(exe):
    states = batch(exe, [program(w) for w in range(512)])
    masks = batch(exe, [program(0, f"apply {picture(w)}") for w in range(512)])
    rows = []
    for i, (s, m) in enumerate(zip(states, masks, strict=True)):
        for response, accept, trace in [(s, i in VALID, expected(i, [])),
                                        (m, i in MASKS, expected(0, [MASKS.index(i)]) if i in MASKS else "")]:
            if (accept and response != trace) or (not accept and not response.startswith("ERROR ")):
                raise ValueError(f"incorrect classification at word {i}")
        rows.append(dict(word=f"{i:09b}", as_state=s, as_operation=m))
    rejections = {}
    for label, bad in negative_cases():
        r = subprocess.run([exe], input=bad, text=True, capture_output=True)
        if r.returncode != 1 or r.stdout or not r.stderr.strip():
            raise ValueError(f"invalid program accepted: {label}")
        rejections[label] = r.stderr.strip()

    with (REGISTER / "occurrences.csv").open(encoding="utf8", newline="") as f:
        cases = [r for r in csv.DictReader(f) if r["translation_no"] != "control"]
    inputs = [program(int(r["input_word"], 2), MESSAGES[int(r["message"], 2)]) for r in cases]
    register = []
    for r, trace in zip(cases, batch(exe, inputs), strict=True):
        if trace != r["input_word"]+" "+r["message"]+">"+r["output_word"]:
            raise ValueError(r["event"])
        register.append(dict(event=r["event"], source=r["input"], rule=r["rule"], trace=trace))
    if len(register) != 800:
        raise ValueError("incomplete register")
    transitions = []
    ids = list(product(VALID, range(16)))
    trials = [program(w, MESSAGES[m]) for w, m in ids]
    for (w, m), trace in zip(ids, batch(exe, trials), strict=True):
        if trace != expected(w, [m]):
            raise ValueError(f"translation mismatch {w}:{m}")
        transitions.append(dict(start=f"{w:09b}", message=f"{m:04b}", final=trace[-9:]))
    # Every possible result is read back from the actual native line emitter.
    for w in VALID:
        m = w % 16
        if readback(exe, program(w ^ MASKS[m], MESSAGES[m])) != w:
            raise ValueError(f"bad rendered output for {w}")
    return {"language-words.csv": table(rows), "register-traces.csv": table(register),
            "translations.csv": table(transitions),
            "language-summary.json": json.dumps(dict(accepted_states=len(VALID), accepted_masks=len(MASKS),
                rendered=len(VALID), transitions=len(transitions), register=len(register),
                rejections=rejections), indent=2) + "\n"}


def branches(exe):
    result = []
    tree = branching.generate_branch_tree((0,)*9, depth=4)
    paths = {n.path: bits.bits_to_int(n.message) for n in tree}
    leaves = []
    def descend(path, sequence):
        if len(path) == 4:
            leaves.append((path, sequence))
            return
        for action, offset in (("0", None), ("+", 0), ("-", 1)):
            m = 0 if offset is None else 8 >> ((len(path)+offset) % 4)
            descend(path+action, sequence+[m])
    descend("", [])
    traces = batch(exe, [program(0, commands(seq)) for _, seq in leaves])
    for (path, seq), trace in zip(leaves, traces, strict=True):
        steps = trace.split()[1:]
        if trace != expected(0, seq) or any(int(step[-9:], 2) != MASKS[paths[path[:i]]]
                                             for i, step in enumerate(steps, 1)):
            raise ValueError(path)
        result.append(dict(path=path, message=f"{paths[path]:04b}", trace=trace))
    return result


def composition(exe):
    rows = []
    for w in VALID:
        programs, traces = [], []
        for a, b in product(range(16), repeat=2):
            body = commands([a, b])
            programs.extend([program(w, body), program(w, f"{body} inverse {body} end"),
                             program(w, MESSAGES[a ^ b])])
            traces.extend([expected(w, [a, b]), expected(w, [a, b, b, a]), expected(w, [a ^ b])])
        seen = batch(exe, programs)
        if seen != traces:
            raise ValueError(f"wrong intermediate states at {w}")
        pairs = seen[0::3]
        for i, (a, b) in enumerate(product(range(16), repeat=2)):
            if pairs[i][-9:] != seen[3*i+2][-9:] or pairs[i][-9:] != pairs[16*b+a][-9:]:
                raise ValueError("different net action")
        rows.append(dict(start=f"{w:09b}", pairs=len(pairs), traces=len(set(pairs)),
                         endpoints=len({p[-9:] for p in pairs}),
                         inverse_returns=sum(p[-9:] == f"{w:09b}" for p in seen[1::3]),
                         changed_on_swap=sum(pairs[16*a+b] != pairs[16*b+a]
                                             for a, b in product(range(16), repeat=2))))
    nested = []
    for depth in range(1, 17):
        body, literal = MESSAGES[1], [1]
        for n in range(depth):
            m = (n+2) % 16
            if n % 2:
                body, literal = f"inverse {body} {MESSAGES[m]} end", [m]+literal[::-1]
            else:
                body, literal = f"repeat 2 {body} {MESSAGES[m]} end", 2*(literal+[m])
        a, b = batch(exe, [program(36, body), program(36, commands(literal))])
        if a != b or a != expected(36, literal):
            raise ValueError(f"nesting mismatch at {depth}")
        nested.append(dict(depth=depth, steps=len(literal), final=a[-9:]))
    limit = batch(exe, [program(0, "repeat 65536 " + MESSAGES[1] + " end")])[0]
    if limit != expected(0, [1]*65536):
        raise ValueError("boundary mismatch")
    tree = branches(exe)
    summary = dict(pairs=sum(r["pairs"] for r in rows),
                   reversed_traces_differ=sum(r["changed_on_swap"] for r in rows),
                   paths=len(tree), distinct_traces=len({r["trace"] for r in tree}),
                   multiplicities=dict(sorted(Counter(r["message"] for r in tree).items())),
                   depths=nested, max_steps=65536)
    return {"pairs.csv": table(rows), "branches.csv": table(tree),
            "composition-summary.json": json.dumps(summary, indent=2)+"\n"}


def run(exe):
    return {**language(Path(exe).resolve()), **composition(Path(exe).resolve())}
