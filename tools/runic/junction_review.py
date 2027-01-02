"""Screen ARG-01 reader decisions for possible opposing labels, without inferring contacts."""
import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import product
import json
import re

from .contact_graph import analyze
from .scale_geometry import DATA, READINGS


def screen(packets):
    """Return necessary candidates only. Matching the physical paths requires review."""
    groups = defaultdict(list)
    readers = {}
    totals = Counter(readings=0, crossing_only=0, junction_only=0, both=0)
    for filename, packet in sorted(packets.items()):
        entries = packet.get("readers", packet)
        if not entries:
            raise ValueError("empty reader packet")
        for reader, data in sorted(entries.items()):
            if not reader.strip() or reader in readers or not data["cases"]:
                raise ValueError("duplicate reader or empty submission")
            counts = Counter(readings=len(data["cases"]), crossing_only=0, junction_only=0, both=0)
            seen = set()
            for case in data["cases"]:
                form, crop = case["form_id"], case["sha256"]
                if (not isinstance(form, str) or not form.strip() or form in seen
                        or not isinstance(crop, str) or not re.fullmatch("[a-f0-9]{64}", crop)):
                    raise ValueError("invalid or repeated form or missing crop digest")
                seen.add(form)
                geometry = case["geometry"]
                analyze(geometry)  # Validate membership, segment references and decision sets.
                for i, contact in enumerate(geometry["contacts"], 1):
                    choices = contact["alternatives"]
                    if len(choices) == 2:
                        counts["both"] += 1
                    else:
                        counts[choices[0]+"_only"] += 1
                        groups[form, crop, choices[0]].append((reader, i))
            readers[reader] = dict(source=filename, **counts)
            totals.update(counts)

    if not readers:
        raise ValueError("missing readings")
    candidates = []
    for (form, crop, choice), crossings in sorted(groups.items()):
        if choice != "crossing":
            continue
        for (a, i), (b, j) in product(crossings, groups.get((form, crop, "junction"), [])):
            if a != b:
                candidates.append(dict(form_id=form, crop_sha256=crop,
                                       crossing=dict(reader=a, contact=i),
                                       junction=dict(reader=b, contact=j)))
    return dict(totals=dict(totals), readers=dict(sorted(readers.items())),
                require_path_review=candidates)


def audit():
    files = {name+".json": (DATA/(name+".json")).read_bytes() for name in READINGS}
    return dict(inputs_sha256={k: sha256(raw).hexdigest() for k, raw in files.items()},
                **screen({k: json.loads(raw) for k, raw in files.items()}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    result = audit()
    encoded = json.dumps(result, indent=2) + "\n"
    if args.check:
        if (DATA/"junction-review.json").read_text(encoding="utf-8") != encoded:
            raise SystemExit("junction-review.json differs from replay")
        print("Verified", result["totals"]["readings"], "readings.",
              len(result["require_path_review"]), "candidate pairs require path review.")
    else:
        print(encoded, end="")


if __name__ == "__main__":
    main()
