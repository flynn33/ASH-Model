"""Mask, forecast and verify a synthetic missing-ray challenge in separate steps."""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
from secrets import SystemRandom, token_hex

from .arg02 import CONTROLS, ORIGIN, TIPS, controls, rays

PROTOCOL = "254b3e95e5230b5583669f839e2f31e6b8cc2c63"


def dump(data):
    return (json.dumps(data, indent=2, sort_keys=True) + "\n").encode()


def digest(data):
    return sha256(dump(data)).hexdigest()


def create(answer_path):
    """Keep the answer key outside the repository until after predictions are committed."""
    if answer_path.resolve().is_relative_to(CONTROLS.parents[3]):
        raise ValueError("store sealed key outside the checkout")
    rng = SystemRandom()
    indices = list(range(8))*4
    rng.shuffle(indices)
    masks, answers = {}, {}
    for n, i in enumerate(indices):
        key = f"Q{n+1:02}"
        masks[key] = [ORIGIN, TIPS[i]]
        answers[key] = [ORIGIN, TIPS[(i+rng.choice((-1, 1))) % 8]]
    private = dict(nonce=token_hex(32), answers=answers)
    with answer_path.open("xb") as f:
        f.write(dump(private))
    return dict(protocol=PROTOCOL, masks=masks, commitment=digest(private))


def forecast(masks):
    """Accept only opaque case names and visible segments."""
    if set(masks) != {f"Q{i:02}" for i in range(1, 33)}:
        raise ValueError("unexpected case keys or leaked metadata")
    predictions = {}
    training = {k: rays(v) for k, v in controls().items() if len(v) == 2}
    for key, visible in sorted(masks.items()):
        tips = rays([visible])
        i = TIPS.index(next(iter(tips)))
        candidates = [k for k, v in training.items() if tips < v]
        if len(candidates) != 2:
            raise ValueError("expected two equally near adjacent pairs")
        baseline, = training[candidates[0]] - tips
        predictions[key] = dict(clockwise=[ORIGIN, TIPS[(i+1) % 8]], nearest=[ORIGIN, baseline],
                                tied=candidates)
    return predictions


def seal(packet):
    return dict(protocol=PROTOCOL, utc=datetime.now(timezone.utc).isoformat(),
                packet_sha256=digest(packet), model_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                dictionary_sha256=digest(TIPS), predictions=forecast(packet["masks"]))


def evaluate(packet, locked, key):
    if (packet["protocol"] != PROTOCOL or locked["protocol"] != PROTOCOL or
            locked["packet_sha256"] != digest(packet) or digest(key) != packet["commitment"] or
            set(key["answers"]) != set(packet["masks"]) or
            locked["model_sha256"] != sha256(Path(__file__).read_bytes()).hexdigest() or
            locked["dictionary_sha256"] != digest(TIPS) or
            dump(locked["predictions"]) != dump(forecast(packet["masks"]))):
        raise ValueError("commitment, code or prediction mismatch")
    trials = {}
    for k, answer in key["answers"].items():
        correct = rays([answer])
        shown = rays([packet["masks"][k]])
        if correct == shown or shown | correct not in [rays(v) for v in controls().values() if len(v) == 2]:
            raise ValueError("answer outside the exercise")
        trials[k] = {m: rays([locked["predictions"][k][m]]) == correct for m in ("clockwise", "nearest")}
    return dict(cases=len(trials), ambiguous=sum(len(p["tied"]) > 1 for p in locked["predictions"].values()),
                results={m: sum(t[m] for t in trials.values()) for m in ("clockwise", "nearest")}, trials=trials)


def read(name):
    return json.loads((CONTROLS / (name+".json")).read_bytes())


def replay():
    return evaluate(read("masks"), read("forecasts"), read("answers"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--create", type=Path, metavar="PRIVATE_KEY_PATH")
    mode.add_argument("--forecast", action="store_true")
    args = parser.parse_args()
    output = create(args.create) if args.create else seal(read("masks")) if args.forecast else replay()
    print(dump(output).decode(), end="")
