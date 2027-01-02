# Does total length resolve the three Kylver collisions?

**ARG-01 · 2 January 2027 · Exploratory development study**

[Earlier position study](positions.md) · [Exact results](length.json) · [Python replay](../../../../tools/runic/length.py) · [Inequality checks](../../../../tools/runic/length_bounds.py)

**Yes, when used together with the two existing measurements.** Under the same endpoint rules, all 28 pairs of the eight selected positions have disjoint sets of attainable triples. This covers all 95 reader combinations across positions. At each of the five positions with repeated readings, one common triple remains attainable by all its eligible readers.

| Position pair | What rules out equality over the full disks |
|---|---|
| 06 and 24 | $R^2-H$ is strictly below $67/25$ at 06 and strictly above it at 24. |
| 07 and 09 | $R^2-6H$ is strictly below $117/100$ at 07 and strictly above it at 09. |
| 10 and 17 | If the length and hull ratios agree, direction spread at the fork must exceed that at the cross. |
| Other 25 pairs | A [previously proved gap](positions.md#all-28-position-pairs) in direction spread or hull ratio persists when a third score is added. |

These are **in-sample distinctions on one stone**. We chose length after seeing the earlier collisions and found the two separating inequalities by exploring these same readings. Their constants are proof parameters for these pairs. The study establishes neither a classification rate on new inscriptions nor a mapping into ASH. It leaves the historical pilot, disputed junction and reserved family unchanged.

## Measurement and repeatability

Let $W$ be the greatest endpoint distance, $A$ twice the convex hull area and $v_i$ the corrected straight segments. Use the [same readers, exclusions, contact model and grouping](positions-math.md#sets-being-compared). Write

$$
L=\sum_i\lVert v_i\rVert,\qquad R=L/W,\qquad H=A/W^2,\qquad D=S/(S+T),
$$

where $S$ sums absolute determinants and $T$ sums absolute dot products over ordered pairs of segment vectors, including self-pairs. Every submitted segment contributes once to $L$, retaining overlap multiplicity.

Uniform scaling multiplies $L$ and $W$ by the same factor. Translation, rotation, reflection and reversal preserve the distances. Subdividing a straight segment in order preserves its total length and the endpoint diameter. Moving the new point off that line can change the score.

The [earlier common placements](positions.md#can-repeated-readings-agree) retain all three scores simultaneously. At 06 and 07 the extra points exactly subdivide straight runs. At 09, 11 and 17 the common placements have identical segment sets. The replay encodes $R$ by the list of rational radicands $\lVert v_i\rVert^2/W^2$ and adds their square roots symbolically, cancelling terms whose ratio has a rational square root. It checks all ten within-position pairs. Positions 10, 22 and 24 have only one qualifying reading each.

The JSON also gives outward intervals for the nominal ratio and conservative outer intervals for $R$ alone. For nominal roots use steps of $2^{-20}$. For endpoint distances use the [earlier outward rounding rule](bounds-math.md#endpoint-model) and add or subtract both radii, clipping negative distances to zero. Bound sums and maxima separately, then divide using opposite limits. The number of submitted runs is always an upper bound, and one run gives exactly 1. Overlap of these intervals cannot decide equality of the triple.

## Why 06 and 24 separate, and why 07 and 09 separate

To test $R^2-hH$ against $k$, compare $L^2-hA-kW^2$ with zero. Both constants are positive in each row above. Let $b_i$ be the nominal run vectors and $u_i$ their lengths rounded strictly upward to a hundredth after clearing denominators and dividing the coordinates and radii by their common divisor. Two applications of Cauchy–Schwarz give

$$
\left(\sum_i b_i\cdot v_i/u_i\right)^2
\ \le\ L^2\ \le\
\left(\sum_i u_i\right)\left(\sum_i \lVert v_i\rVert^2/u_i\right).
$$

**Upper side, 06 and 07.** Use the right-hand side for $L^2$. Substitute a displaced nominal longest pair for $W$ and the signed double area of a nominal hull triangle or quadrilateral for $A$. Both substitutions increase or retain the expression. The [diagonal argument](bounds-math.md#printed-position-17) covers all displaced orders of four vertices.

**Lower side, 24 and 09.** Negate the expression and use the left-hand side for $L^2$. Test each possible diameter pair and each possible counterclockwise hull cycle. A pair may be discarded only when its distance upper bound is smaller than another pair’s lower bound. The [hull test](positions-math.md#hull-ratio) excludes a directed edge only when a site stays strictly to its right throughout the disks. A triple of guaranteed positive area excludes collinearity.

The resulting upper expressions are quadratic in the displaced sites. For each one, clear positive denominators and use the [integer positive-definiteness test](positions-math.md#direction-spread) to certify strict negativity over all disks simultaneously. This includes the relaxation of ambiguous endpoints. The result file records the pair and cycle indices in the order assigned by [vertices](../../../../tools/runic/endpoint_model.py). There are six upper checks, eight lower checks for 24 and sixteen lower checks for 09, all successful. No numerical search or drawing precision enters the replay.

## Why the cross at 10 and the fork at 17 separate

For each eligible reading the replay certifies that the stem is the unique diameter. In the zero-based site order, the stem runs from 0 to 1. The other two tips are 2 and 3. All four triples in cyclic order $(0,3,1,2)$ stay strictly counterclockwise throughout the endpoint disks, verified by the [signed triangle bounds](positions-math.md#hull-ratio). Thus the stem and the line joining the other two tips are the diagonals of a convex quadrilateral.

Normalize the stem to unit length. Suppose $H$ and $R=1+\ell$ agree. At 10 the second run has length $\ell$ and transverse component of magnitude $H$, since twice the area is the absolute determinant of the diagonals. So

$$
S_{10}=2H,\qquad T_{10}=1+\ell^2+2\sqrt{\ell^2-H^2}.
$$

At 17 the two arms $a,b$ start at the same stem tip. Their lengths add to $\ell$. Their transverse components have opposite signs and absolute values adding to $H$. Strict convexity gives

$$
S_{17}=2H+2|\det(a,b)|>2H.
$$

Write $x,y$ for the absolute longitudinal components. Apply the triangle inequality to the two arm vectors after taking both components in absolute value. Then $(x+y)^2+H^2\le\ell^2$. Also $|a\cdot b|\le\lVert a\rVert\lVert b\rVert$. Hence

$$
T_{17}\le 1+\ell^2+2(x+y)\le T_{10}.
$$

Therefore $D_{17}>D_{10}$ whenever the other two scores agree. No interpretation of the crossing at 10 is required.

## Replay

From the checkout root run the following commands with Python 3.12. Only the last command needs pytest.

~~~sh
python3.12 -m tools.runic.positions --check
python3.12 -m tools.runic.length --check
python3.12 -m tools.runic.length --proof 07-09
python3.12 -m pytest tests/runic/test_length.py
~~~

The [tests](../../../../tests/runic/test_length.py) compare the matrices to independently computed scalar expressions and check 768 boundary placements of the cross and forks. The proofs cover the continuous disks. The [source and reuse notes](scaling.md#sources-and-reuse) apply to the corrected Kylver inputs.
