# ARG-20 · What the angles in corrected geometry tell us

**2 January 2027 · Completed for the registered drawings and controls**

[Plan](../../plans/ARG-20.md) · [Protocol published before the calculations](https://github.com/flynn33/ASH-Model/commit/af0dbd8287e7ad63f3898b9d2bc781696b6f8d60) · [Every contact](contacts.json) · [Exact constructions and bounds](bounds.json) · [Control counts](controls.json)

**A straight X fits all four Kylver 07 readings simultaneously.** Its smaller opening must be less than 39° under the recorded endpoint limits. The two contacts at 09 and the intersections at 10 and 24 all require larger openings. Those four contacts can also share **any one angle from about 54.46° to 59.04°**. The intervals show why a single corrected drawing can be misleading about which angle was intended.

![Corrected straight X with a 37.40 degree opening and three other drawings sharing a 56.31 degree opening](openings.svg)

These are possible placements. At 07 we impose two straight through lines. At 09 we choose parallel staves to construct a match. Neither assumption is a historical finding. The original [four-arm placement at 07](../ARG-15/witnesses.json) and the unequal openings at 09 remain possible. All calculations use corrected straight segments on one development object. No photograph, hidden target or new measurement enters the calculation.

## What counts as an angle?

Start at a contact and follow the outgoing rays once around it. Record the angle from each ray to its next neighbor, including any sector wider than 180°. A bend has two sectors, a branch on a straight stave has three, and a pair of intersecting straight lines has four. Two through lines necessarily give alternating equal and supplementary angles. That repetition is forced by the construction. It supplies no independent evidence for a pattern.

For consecutive vectors $u,v$, reduce the pair $(u·v,\det(u,v))$ to integers with no common factor, keeping both signs. The direction of this pair determines the entire sector. Positive uniform scaling by $s$ multiplies both entries by $s^2$, so the reduced pair does not change. Translation, rotation, segment endpoint reversal and inserting an exact straight subdivision leave the intrinsic sectors unchanged. Reflection reverses their cyclic order. Compare whole drawings under one reflection. Reversing one branch independently can change the drawing.

### Published corrected placements

The [15 existing machine readings](../ARG-15/README.md#what-the-kylver-evidence-supports) contain 26 contact records and 70 sectors. Four records are exact straight subdivisions in these placements. They add no bends. The table summarizes one common placement per position. Repeated readings share those placements by construction.

| Kylver | Readings | Angles in degrees, rounded | What the geometry permits |
|---|---:|---|---|
| 06 | 2 | 86.33, 273.67 | One bend after two redundant splits in D |
| 07 | 4 | 36.71, 149.50, 38.02, 135.78 | Four arms. The alternative X below also fits. |
| 09 | 2 | 51.67 and 49.84 | Smaller crossbar angles. Each also has a supplement and a straight sector. |
| 10 | 1 | 62.79, 117.21, repeated | Two through lines |
| 11 | 2 | None | One segment with no contact |
| 17 | 2 | 50.06, 30.07, 279.87 | The stem separates two acute sectors. The third is reflex. |
| 22 | 1 | 92.08, 91.15, 93.18, 83.60 | Smaller angle at each of four bends |
| 24 | 1 | 79.18, 151.26, 146.73, 174.62 and 58.96 | Four smaller bend angles and the smaller angle of two through lines |

At 17 the [stem bounds](../ARG-01/sensitivity.md#what-stays-fixed-even-when-all-endpoints-move) certify positive projections on both arms and opposite determinant signs for every allowed displacement. Each arm stays less than 90° from the stem, on opposite sides. The remaining sector therefore exceeds 180°. **This pattern survives even though the arm-to-arm opening can cross 90°.**

At 10 and 24 the angles are identical for a crossing and a junction on the same lines. The [17 constructed assignments and seven unresolved continuations](contacts.json) retain their original statuses. A possible straight continuation cannot tell us whether a path actually continues or whether strokes connect. The historical dispute criterion remains open.

## Which openings can coincide?

Use the smaller angle between supporting lines. For a position with multiple readers the same corrected placement must fit every reading. Each endpoint must stay in its original closed disk. A shared endpoint moves as one point. Interior markers at 10 and 24 stay fixed. We preserve the order along each segment. The endpoints and radii scale together.

| Opening | Outer bounds in degrees, rounded out to 0.01° | Demonstrated possibilities |
|---|---:|---|
| 07, conditional straight X | 35.14–39.00 | A continuous interval from 37.048° to 37.804° approximately |
| 09, first stave | 41.71–62.60 | Common interval below |
| 09, second stave | 39.34–61.24 | Common interval below |
| 10 | 53.45–72.13 | Common interval below |
| 24 | 47.65–70.28 | Common interval below |

Outer bounds enclose every possibility and need not be attainable at their ends. The demonstrated intervals are inside the feasible sets. Of the ten comparisons, four are strictly separated and six have a simultaneous match. These are exact comparisons on five openings, with shared data throughout.

### The straight X

The four tip quadrants persist throughout the disks. Only diagonally opposite tips can share a through line. Both other pairings would put two opposite rays in the same horizontal or vertical half-plane. Use center $(39,116)$ in crop pixels and the lines

$$
x=39+m(y-116),\qquad x=39-n(y-116).
$$

On the first line choose tip heights 27 and 199. On the second use 34 and 196. Keep the intermediate points of B and C on the second line at heights 49 and 60 respectively. The [checks](../../../../tools/runic/angles/feasibility.py) verify all occurrences at slope pairs $(19/60,29/82)$ and $(10/31,29/80)$. Linear interpolation of the slopes moves each endpoint on a segment inside its disk. The smaller angle increases continuously with both slopes and has tangent $(m+n)/(1-mn)$. The resulting interval of tangents is $[194/257,1699/2190]$. Some endpoints touch a disk boundary. These examples establish feasibility under the stated closed-disk rule.

**Why the X cannot match 09.** Reader B confines the center to $x≤39$ and $113≤y≤119$. Reader A places the two left tips at $x≥10$, one at height at most 29 and the other at least 194. Their horizontal distances to the center are at most 29. The two tilts from vertical have tangents bounded by $29/(y-29)$ and $29/(194-y)$. The product $(y-29)(194-y)$ is concave and at least 6750 on that interval. The addition formula gives

$$
\tan θ_{07}≤\frac{29·165}{6750-29^2}=\frac{4785}{5909}<\frac{13}{16}.
$$

An independent check on reader C at 09 uses only the endpoint disks. For the crossbar vector $(x,y)=(44,27)$ with error radius 8, $6x-7y=75>8\sqrt{85}$. For either stave, $(15,153)$ or $(20,145)$ with radius 6, $2y-11x≥70>6\sqrt{125}$. All components stay positive. The crossbar slope $b=y/x$ stays below $6/7$ and either stave slope $a=x/y$ below $2/11$. Thus $(1-ab)/(a+b)>13/16$. The strict gap follows without rounding to degrees.

**General outer bound.** A vector of length $L$ with endpoint radii summing to $r<L$ can turn by at most $\arcsin(r/L)$ by tangency to its error disk. The replay rounds the tangent $r/\sqrt{L^2-r^2}$ upward in steps of $2^{-20}$. It adds the two rotation limits, then expands the nominal line angle in both directions by that amount. It checks that no bound reaches 0° or 90°. Intersect the reader intervals and apply the additional X bound above. This allows independent movements for an outer bound only.

### A continuous family of shared openings

Choose **any** $t=\tan θ$ in $[7/5,5/3]$. Define $m(k)=(1-kt)/(k+t)$ and $n=(t-1/3)/(1+t/3)$. The following constructions have exactly that same opening by the dot product and determinant test.

- **09.** Use $k=1/10$. Start the two staves at $(3,31)$ and $(183/4,39)$ and extend each with horizontal change $k$ per unit vertical change to height 184. Draw the crossbar from $(191/20,193/2)$ on the first stave with slope $m(k)$ to the second. Both endpoints fall strictly inside the staves.
- **10.** Pass both lines through $(34,113)$. Use $k=3/25$ for the change in $x$ per unit $y$ on the first, ending at heights 40 and 187. Take the second with slope $m(k)$ at horizontal coordinates 9 and 59.
- **24.** Keep the first three runs fixed. Place the end of run 4 at $(45-15n,96)$. Start run 5 there and end it at $(45+35n,146)$. Run 6 goes from $(175/3,71)$ to $(25,171)$. The lines meet at $(45,111)$.

The replay checks both extremes against all original disks. The greatest displacement is 96% of its radius. As $t$ increases, $m$ decreases and $n$ increases. Every moving endpoint travels monotonically along a fixed segment, including the second crossbar tip, whose horizontal travel from the first is $(171/4-8k)/(1-km)$. Convexity of each disk keeps the whole segment inside. No contact order changes. At 24 run 6 starts below the first three runs. Where its height overlaps run 4, its horizontal coordinate is at least 50 while run 4 stays at or below $375/11$ in that coordinate. Run 5 begins at height 96 beyond the earlier bends. Runs 5 and 6 have distinct directions throughout.

This construction deliberately matches the angles. It demonstrates that the endpoint data cannot select a unique shared value. Estimating a preferred angle from these same placements would count a constraint we imposed as a discovery.

## What order adds

The [constructed controls](protocol.md#constructed-comparisons) hold relative lengths fixed within each comparison group. The baseline includes the three ARG-15 scores, incidence and ordered contact positions. A false tie means the description matches but no similarity of the complete drawings exists. Each angle test below keeps the baseline.

| Family | Pairs | True similarities | False ties at baseline | False ties with angles |
|---|---:|---:|---:|---|
| One junction, 256 drawings grouped by ray count | 6,307 | 759 | 1,152 | 440 with sorted sectors, 64 with all pairwise smaller angles, **0 with cyclic sectors** |
| Five branches on a frame, 120 drawings | 7,140 | 56 | 7,084 | 7,084 pooled, 348 in unsigned sequence, **0 with a common direction along the side** |
| Three stepped paths | 3 | 1 | 2 | **2** with the full turn sequence |

No true similarities were separated. The controls are finite and deliberately structured. Many comparisons reuse the same drawing. At a single junction, the long rays fix the axes up to the eight symmetries of a square. In the frame, only the identity and reversal of the entire branched side preserve the labeled geometry up to similarity. A whole reversal also reverses all vertical signs.

**A reproducible example.** Keep the four outer tips at $(±10,0)$ and $(0,±10)$. Add four short rays from the same center in each drawing.

| Drawing | Additional tips | Adjacent sectors starting at the positive horizontal axis |
|---|---|---|
| A | (4,3), (3,4), (−3,4), (−3,−4) | α, γ, α, α, β, β, α, 90° |
| B | (4,3), (3,4), (−4,3), (−4,−3) | α, γ, α, β, α, α, β, 90° |

Here $α=\arccos(4/5)$, $β=\arccos(3/5)$ and $γ=\arccos(24/25)$. Both have $D=1047/2144$, $H=1$, $R^2=9$, equal relative lengths and the same 28 pairwise angles as a multiset. Only A has adjacent β sectors. Rotation, reflection and uniform scaling preserve that difference.

**Next test.** Look for a repeated angular relationship between two contacts on the same corrected rune, while keeping all connected strokes consistent. Compare the range forced by the geometry with the range obtainable by moving supported endpoints. Use relative lengths only as controls. The [stepped paths](../ARG-15/README.md#why-the-stepped-paths-still-tie) show why angles alone cannot identify every drawing. Independent inscriptions and matched non-runic controls are still needed to evaluate specificity.

## Reproduction and review

Use Python 3.12 and the repository test environment from the checkout root.

~~~sh
python3.12 -m tools.runic.angles.arg20 --check
python3.12 -m tools.runic.angles.arg20 --rebuild ../angles-replay
python3.12 -m pytest tests/runic/test_arg20.py
~~~

The [driver](../../../../tools/runic/angles/arg20.py) verifies the protocol, its three data inputs and the [inventory](manifest.json). The [tests](../../../../tests/runic/test_arg20.py) check exact coordinates, moves, common angles, control counts and the nine scale factors. The independent bearing check uses a numerical comparison within $10^{-10}$ degrees solely for display verification. Classifications use rational arithmetic. Separate machine checks reproduced the ray orders and all 70 angles, verified the constructions and enumerated all 13,450 control pairs. This is arithmetic review on shared inputs.

In the outputs, ray `s3.0` points toward endpoint 0 of segment `s3`. A sector runs from its ray to the next in increasing bearing from +x toward +y, clockwise on the crop. The last returns to the first. `squared_fractions` records squared movement divided by squared radius for each endpoint in source order. Keep the [recorded observations](../ARG-01/transcription.md) unchanged. Credit for the underlying Kylver geometry goes to [Gunnar Creutz](https://commons.wikimedia.org/wiki/File:Kylverstenens_futhark-inskrift_1384-1385.jpg), [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/). The derived geometry and figure use the same license. Changes comprise straight-segment placements, alternative endpoints, angle annotations and layout.
