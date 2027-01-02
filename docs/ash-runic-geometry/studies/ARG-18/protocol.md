# ARG-18 · Connected path protocol

**2 January 2027 · version 1 · constructed controls only**

[Approved plan](../../plans/ARG-18.md) · [Starting revision](https://github.com/flynn33/ASH-Model/commit/8c897050c237339c73e3c54a46b340c66674cee2) · [Earlier fits](../controls/README.md)

Use the following SHA-256 inputs relative to the runic documentation root. The definitions below supply all new data. There are no historical targets.

| Input | Digest |
|---|---|
| `plans/ARG-18.md` | `8b2b8fda1db5271e15fa61f3bf0ff6b2695cdf6d9e9d3ad8c05be8f96aa55525` |
| `baseline.json` | `e3c091f2d1cbe706e95ac59eeb5998b688da101a2f61a422ea07065727adef05` |
| `studies/controls/fits.json` | `d55620f8733d2e95d55ed580fdce70a320aa0f78d72e3aba52817b64f4fb2958` |

## Fixed diagrams

Use integer plane units and columns a = (2,0), b = (0,2), with c = (2,2) in the three-column cases only. Start at the all-zero label. Cover the following directed diagrams. Uppercase denotes a negative step. Use each generating step sequence both as fixed labels and as an unlabelled coordinate target, except for the explicitly unlabelled tie.

| Name | Edges, in order | Target steps or positions |
|---|---|---|
| Cycle | 01, 12, 23, 30 | abAB |
| Repeat | 01, 12, 23 | aba |
| Diamond | 01, 12, 03, 32 | abba |
| Coincident | 01, 12, 03 | abc, vertices 2 and 3 distinct |
| Merged | 01, 12, 02 | abc, same vertex 2 on both routes |
| Tie | 01 | vertex 1 at (1,1), two columns |

An edge ij goes from vertex i to j. Repeated vertex IDs require a common label in the binary methods and a common location in all methods. Distinct IDs may share a label or location. Interior crossings imply no incidence. Include a second placement translated by (7,−3) with the same known origin shift. For each legal binary path check the reversed walk from its terminal label. Keep the alignment fixed. Do not tune the columns.

## Exact replay

Enumerate all signed column assignments in edge order, with lowercase a through the final column followed by uppercase in the same order. A fixed word costs one trial. Each unlabelled word including rejected ones costs one trial. Use a common budget of 256 per search and repeat with one fewer trial than the size of each unlabelled search space as an exhaustion check. Report exhaustion without a decision.

Compare directed bit flips and matrix multiplication against a separate planar construction from subset sums with single-element addition or removal. Require identical feasible assignments, labels, coordinates, squared losses and all minimizing ties. Compare both with unrestricted signed planar sums subject to common locations. Sum squared location errors once per vertex. A zero loss is exact. Retain positive minima and distinguish an empty feasible set from budget exhaustion. Every binary assignment must be available at the same cost in the unrestricted plane.

## Completion test

For each dictionary use all ordered pairs of distinct positive columns as visible steps from zero. Hide a third terminal step and allow all signed columns, including backtracking. Enumerate every legal completion for each model. Publish the sets and the differences. No answer key or accuracy estimate applies. If a difference exists, the proposed future challenge retains visible prefixes with more than one planar completion and a strict reduction under binary occupancy. Selection may use only the visible prefix and frozen columns.

Release the diagrams, trial counts, losses and ties in `paths.json` and `assignments.csv` alongside the Python checks. A discrepancy between the two binary methods stops interpretation. Equal completion sets leave the challenge uninformative. A difference establishes a constraint on these fixtures alone. This study cannot select a dimension or establish an ASH translation.
