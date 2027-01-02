# ARG-18 · Which paths can the projection exclude?

**2 January 2027 · Constructed diagrams only** · [Registered protocol](https://github.com/flynn33/ASH-Model/blob/6cee21ff16160f94ebd3b95b20ce0ca49d346454/docs/ash-runic-geometry/studies/ARG-18/protocol.md) · [Trials and completion sets](paths.json) · [Every minimizing assignment](assignments.csv)

**A common binary vertex label restricts the next step.** Across eight constructed prefixes, the restriction reduced 44 signed-step options to 22. An equivalent planar calculation using labelled subsets made exactly the same exclusions. No concealed answers were used. These counts measure the size of a choice set. They give no prediction accuracy.

## Why the two binary methods agree

For a matrix with columns $m_i$, a binary vertex $x$ projects to the sum of the columns with $x_i=1$. Its set of occupied indices determines $x$ uniquely. Flipping a zero bit adds the corresponding column. Flipping a one bit subtracts it. This gives a bijection between walks on binary vertices and walks on labelled subsets. It preserves incidence, projected coordinates, losses and every tie for any number of columns.

A planar calculation that omits occupancy can take either sign at each step. It can therefore reproduce every admissible binary drawing. For a free terminal edge with $d$ distinguishable signed pairs, each binary state permits exactly $d$ of the $2d$ choices. The halving observed here follows from this rule. Unknown assignments, a shared terminal vertex or restrictions on retracing an edge can change that count.

## What the paths show

Use a = (2,0), b = (0,2) and, for the two coincidence cases, c = (2,2). Uppercase reverses the step. The following table covers one placement with labels withheld. Loss is summed squared position error in plane units, counting each vertex ID once. Reusing the same position or label for different IDs is allowed.

| Diagram | Words tried per method | Feasible binary / free | Minimum binary / free loss | Minimizing words, binary / free |
|---|---:|---:|---:|---|
| Cycle | 256 | 8 / 36 | 0 / 0 | abAB / abAB |
| Repeat | 64 | 8 / 64 | 8 / 0 | abB / aba |
| Diamond | 256 | 8 / 36 | 0 / 0 | abba / abba |
| Coincident | 216 | 27 / 216 | 0 / 0 | abc / abc |
| Merged | 216 | 0 / 12 | infeasible / 0 | none / abc |
| Tie | 4 | 2 / 4 | 2 / 2 | a and b / a and b |

After **ab**, both coordinates are occupied in the two-column case. The free plane allows **a**, **b**, **A** and **B**. Only **A** and **B** can extend the binary path. The nearest binary alternative to **aba** ends at (2,0) instead of (4,2), for loss 8. When the word **aba** is mandatory there is no binary assignment.

The labels `110` and `001` both land at (2,2). Keeping distinct endpoint IDs permits **abc** via two routes. Requiring one shared vertex makes a triangle. Every binary edge reverses the parity of the vertex weight, so no odd cycle can close, even if every step is relabelled. The four-edge cycle and the two routes through the diamond both close.

## Scope and next comparison

For each method the 1,012 unlabelled words plus five fixed words were checked at each of two translations, giving 2,034 trials. The searches agreed across placements. Budget tests stopped each unlabelled search one trial early and returned no decision. Binary and subset methods agreed on all feasible words, coordinates, labels and losses. The independent check assigned vertex labels first and recovered the same feasible words and costs. All calculations use integers with zero tolerance.

As [registered](protocol.md), a future masked challenge may use visible prefixes admitting multiple planar choices and a strict reduction under binary occupancy. Retain the full screening denominator and every excluded prefix. Score both models on the same withheld endings, including any true step the restriction eliminated. This tests occupancy. Dimension selection and ASH-specific effects still require the [dimensional comparison](../../plans/ARG-12.md) and [paired prediction test](../../plans/ARG-19.md).

## Reproduce

From the repository root with Python 3.12, run the following commands. The optional rebuild requires a new directory.

~~~sh
python3.12 -m tools.runic.arg18 --check
python3.12 -m pytest tests/runic/test_arg18.py
python3.12 -m tools.runic.arg18 --rebuild ../replayed-paths
~~~

The [replay](../../../../tools/runic/arg18.py) checks the protocol and its three input digests, generates both outputs and compares their bytes. The [tests](../../../../tests/runic/test_arg18.py) include the independent enumeration, reversed transitions, an altered input, a truncated table and exhausted searches. Placement 0 is the original frame and placement 1 adds (7,−3). The ordered digests in each run cover all feasible words at those two placements. Rejected searches and empty sets remain visible in the JSON. No historical record entered the calculation.
