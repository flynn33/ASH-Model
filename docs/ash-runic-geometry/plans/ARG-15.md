# ARG-15 · Junction position and order

[Roadmap](../ROADMAP.md#next-research-phases) · [Shared review rules](README.md#follow-up-studies)

**Open · Can start with corrected straight segments.** How much of the information lost by direction spread, hull ratio and length ratio can we recover by measuring where branches meet?

## 1. Fix the comparison

Use the [angular controls](../studies/ARG-01/source-review.md) and the same [15 eligible Kylver readings](../studies/ARG-01/length.md). Keep the three scores unchanged. Compare four descriptions in order.

1. Direction spread, hull ratio and normalized length alone.
2. Add the incidence graph, retaining separate crossing and junction decisions.
3. Add each junction's distance to the nearer end as a fraction of the through-run length.
4. Replace those individually folded distances with the ordered positions along each whole run.

Record an explicit empty list for a supported run without internal junctions. Record unknown geometry separately. Freeze the comparison in `protocol.md` before the systematic run.

## 2. Preserve the run

For a supported continuous straight run from $A$ to $B$ and interior junction $P$, use

$$
u(P)=\frac{(P-A)\cdot(B-A)}{\lVert B-A\rVert^2}.
$$

Require distinct endpoints, collinearity and $0<u<1$. Join only documented continuations. Ignore redundant straight subdivisions while retaining their provenance. Preserve bends, gaps, endpoint contacts and incident branches in the graph. An unconnected crossing adds no junction.

Compare the sorted list of positions with its whole reversal $(1-u_k,\ldots,1-u_1)$ under a single consistent graph correspondence. Keep each contact attached to its incident branches. Reversing one position independently can erase the spacing between branches.

## 3. Challenge the description

These are known, constructed checks. They cannot serve as independent validation.

| Corrected drawing | Expected result |
|---|---|
| Side-four square with a bar at height 1, 2 or 3 | Distinguish 1 from 2. Match 1 with 3 under reflection. |
| Same square with bars at heights (1, 1.5) or (1, 2.5) | Both give $D=4/9$, $H=1$, $R^2=18$. Both fold to 1/4 and 3/8 per side. Ordered positions retain spacings of 1/8 and 3/8 of the side. |
| Identical X with two recorded connectivity choices | Retain two graph alternatives even when all endpoints coincide across readings. |
| Seven-segment digits | Separate 3 from 2 and 5 by incidence. Preserve the mirror pair 2 and 5 and the half-turn pair 6 and 9. |

For the two-bar check, horizontal length totals 16 and vertical length totals 8. The diameter squared is 32. Replay with [the existing exact scorer](../../../tools/runic/angular_controls.py) after splitting both sides at both junctions.

## 4. Test repeatability

Vary supported vertices jointly within the original endpoint disks and retain every admissible graph. Require one placement per reading satisfying all measurements together. Report a witness, a proof of separation across all alternatives or an unresolved case. Compare the 28 position pairs and all five repeated positions with the existing baseline. Record any loss of common agreement.

## 5. Review

Publish `runs.csv`, `comparisons.csv` and `witnesses.json`. Independently check exact examples by comparing all squared vertex distances divided by squared diameter under one incidence-preserving correspondence, after removing redundant subdivisions. Require invariance under translation, uniform resizing, rotation, reflection, endpoint reversal and exact subdivision. A failed control rules out that implementation. A remaining collision limits the description. No outcome assigns an ASH bit or resolves a historical dispute.
