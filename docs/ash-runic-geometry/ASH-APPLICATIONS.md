# ARG-26 · What can runic geometry contribute to ASH?

**Original questions · 2 January 2027** · [Roadmap](ROADMAP.md) · [Finite mathematics](MATHEMATICS.md) · [Register](register/v1/README.md)

**Which operations on a drawing have a consistent meaning in ASH, and when would keeping more of the geometry improve a decision?** The measurements below established where information is lost. See the [completed experiments and integration decisions](studies/ARG-26/README.md) for the results of the [frozen protocol](studies/ARG-26/protocol.md).

## When can geometry represent an ASH operation?

Choose a geometric operation $R$ independently of the code. For each eligible drawing $g$, encode the drawing before and after the operation using the same feature map $\phi$ and crossing rule. Compute the difference

$$
\Delta_R(g) = \phi(R(g)) \oplus \phi(g).
$$

For one fixed ASH message to represent this operation, the difference must be the same codeword $uG$ on every eligible input. A zero difference means that the state cannot see the change. Different valid codewords would require a choice that depends on the input. Check this on fresh constructions and retain every failure. Selecting a target by XOR first would guarantee the result by design.

**One limit already follows.** The [runic encoder](../../tools/runic/geometry/arg24.py) stores the presence of a cycle in coordinate 8. Every [ASH codeword](../../src/ash_model/code.py) has a zero there. Closing the first loop in an acyclic drawing changes that bit, so it cannot be a code translation under this map. It can still be encoded as a new observation.

## What ASH keeps

### Drawings and states

Fehu and Hagalaz both encode as `000100100`. Each has parallel lines and three-way junctions. In [the corrected coordinates](register/v1/drawings.json), Fehu's central line continues beyond both contacts. Hagalaz's connecting line stops at both. The [eight predicates](studies/ARG-24/feature-map.json) record the presence of a continuing line at a junction. They omit which line continues.

| Reading of the 25 inputs | Different states | States shared by two inputs | Occupied orbits |
|---|---:|---:|---:|
| Continue through a crossing | 18 | 7 | 12 |
| Allow turns at a crossing | 19 | 6 | 12 |

Count each input once per rule using the identity rows of [the register](register/v1/occurrences.csv). If a lookup can return only one ID per state and each input is requested once, at most 18 or 19 answers can be right. An orbit alone allows 12. An extra bit could label each member of a pair in this sample. The harder question is whether a geometric rule for that bit works on unfamiliar drawings.

### Paths and operations

The [default branch tree](../../src/ash_model/branching.py) has 81 depth-four paths. It groups them into 16 operator messages. For example, `00+-` and `+-00` make the same two turns at different times. Both finish facing the same way and select `1010`, yet their endpoints differ. The tree retains both paths. [Candidate scoring](../../src/ash_model/reconstruction.py) sums their weights with the other paths for that message.

All 256 admissible starting states produce the same default distribution over messages. Holding the image, history and settings fixed, changing only the starting state changes the translated states but leaves the ranking unchanged. A geometric contribution must enter a decision that actually uses it.

## First proposed use · Structural retrieval

Treat a state as a way to find candidates. Preserve the full drawing, crossing rule, stable ID and source for verification. This follows the distinction between addresses and records in [ASH-Net, sections 2.1 and 4](../ash-network/preprint-v0.1/ASH-Network_Preprint_Draft_v0.1.md). No runic integration is assumed.

1. **Define a query.** Given a junction pattern, retrieve records with the same ordered contacts and continuing lines. Establish correct IDs from complete graphs independently of the feature bits. Include queries with no answer. Keep variants of a drawing in one evaluation group.
2. **Compare like with like.** Use the 25 inputs for development. Freeze the rule before testing fresh non-runic line diagrams. Compare a full scan, plain feature lookup, Hamming distance, and ASH orbit lookup. Test the same extra contact information with and without ASH. Match the index budgets and use one final graph check.
3. **Decide.** Count missed IDs, false returns, ties, records inspected and bytes stored. Prefer an index only if it reduces work at equal accuracy and storage. If ordinary indexing gives the same gain, credit the contact information alone. Keep all ambiguous records.

## Second proposed use · Branch selection

First check whether any of the 16 existing candidates improves on the default choice against withheld high-resolution targets. If there is room to improve, test whether visible turns and junctions help rank that same candidate set. Compare the current score, an edge-based score and geometry with and without ASH branch weights. Use identical source patches and candidate budgets. Measure error against the withheld targets, failures and runtime on unseen diagram families.

Keep the [image feature contract](../../src/ash_model/features.py) separate. Coordinate 8 measures temporal change there and a cycle in the runic map. Both use coordinate 9 for parity. The [generator and decoder](../../src/ash_model/code.py) stay fixed. The [earlier direction test](studies/ARG-25/report.md) recorded 61 abstentions with its ASH filter. Report coverage alongside accuracy in any new prediction test.

## Replay the starting measurements

Run from the repository root with the project dependencies. This checks the counts and branch example only.

~~~sh
PYTHONPATH=src python3.12 - <<'PY'
import csv
from collections import Counter
from ash_model.bits import int_to_bits, is_integrity_valid
from ash_model.branching import aggregate_leaf_weights, generate_branch_tree, leaf_nodes

with open("docs/ash-runic-geometry/register/v1/occurrences.csv", encoding="utf-8", newline="") as f:
    rows = [r for r in csv.DictReader(f) if r["translation_no"] == "0"]
for rule, expected in [("through", (18, 7, 12)), ("joined", (19, 6, 12))]:
    inputs = [r for r in rows if r["rule"] == rule]
    counts = Counter(r["input_word"] for r in inputs)
    assert len(inputs) == len({r["input_no"] for r in inputs}) == 25
    assert max(counts.values()) == 2
    result = len(counts), list(counts.values()).count(2), len({r["orbit"] for r in inputs})
    assert result == expected
    print(rule, result)

states = [s for s in map(int_to_bits, range(512)) if is_integrity_valid(s)]
priors = [aggregate_leaf_weights(generate_branch_tree(s)) for s in states]
assert len(states) == 256 and len(priors[0]) == 16
assert all(p == priors[0] for p in priors)
paths = {node.path: node for node in leaf_nodes(generate_branch_tree(states[0]))}
a, b = paths["00+-"], paths["+-00"]
assert len(paths) == 81 and a.message == b.message == (1, 0, 1, 0)
assert a.heading_radians == b.heading_radians and a.end != b.end
print(len(states), len(paths), len(priors[0]), a.end, b.end)
PY
~~~
