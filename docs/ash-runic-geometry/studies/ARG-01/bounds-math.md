# Endpoint bounds for direction spread and hull ratio

[Results](bounds.md) · [Comparison design](bounds-plan.md) · [Exact values](bounds.json) · [Replay code](../../../../tools/runic/score_bounds.py)

**2 January 2027 · ARG-01 · Development calculations**

The outer intervals enclose every permitted score. An inner interval certifies a set of values the score can actually attain. The gap between these intervals measures what these calculations leave undetermined. The limits need not be sharp.

## Endpoint model

Let $p_i$ denote a recorded endpoint and $e_i$ its displacement, with $\lVert e_i\rVert\le r_i$. Disk constraints are closed. Each straight run must have distinct ends. At a junction-only contact, copies of the same endpoint use a common displacement with the smallest incident radius. The [model](../../../../tools/runic/endpoint_model.py) joins only matching endpoints of the named runs.

Of 112 repeated endpoint locations, 88 have a junction alone and 24 allow crossing or junction. Outer bounds let the latter move separately. This enlarges the search space and can weaken a bound. All constructed placements move repeated sites together and check every radius. Interior contact annotations do not create new endpoints. No intersection, continuation or angle is reconstructed. These are scores of the submitted lines with fixed labels, without imposing a geometric realization of the entire contact graph.

A zero-length run at a proposed placement is excluded. The outer estimates remain valid even if the larger relaxed search space includes such a placement. The code rejects a zero-length saved run or missing support.

All comparisons use rational arithmetic. For the general bounds, let $R=\max_i r_i$. Round square roots up to the next multiple of $R/2^{20}$ by integer square root and an exact equality check. When $R=0$ evaluate the saved score directly. This convention scales with the input. It controls numerical precision only.

## Direction spread

Let $v_i$ denote each segment vector. As in the [orientation study](invariance.md), take ordered pairs including self-pairs, and write

$$
S=\sum_{i,j}|\det(v_i,v_j)|,\qquad T=\sum_{i,j}|v_i\cdot v_j|,\qquad D=\frac{S}{S+T}.
$$

For a signed dot product or determinant the displaced value is $a+g+q$. Here $a$ is the recorded value, $g=\sum_k g_k\cdot e_k$ collects the linear terms at each endpoint, and $q$ is bilinear in the two vector errors. Then $|g|\le L=\sum_k r_k\lVert g_k\rVert$ and $|q|\le E$, the product of the two runs’ radius sums. A self-determinant vanishes. A self-dot has nonnegative remainder.

For $M=\max(|a|,L)>0$, the chord across $[-M,M]$ bounds $|a+g|$ above by $M+(a/M)g$. Add $E$ for the remainder. When $M=0$ use $E$ alone. A lower affine bound is $|a|+\operatorname{sign}(a)g-E$ if $|a|>L+E$, and zero otherwise. Omit the lower error penalty for self-dots. Summing yields affine bounds for $S$ and $T$.

For any trial $d$, test the sign of $(1-d)S-dT$. Combine the appropriate upper or lower affine expressions first, then apply the disk bound to the **combined** gradient at each site. This respects cancellation at a shared junction. A nonnegative lower limit proves $D\ge d$, while a nonpositive upper limit proves $D\le d$. The [implementation](../../../../tools/runic/direction_bounds.py) uses 20 bisections for each side and returns only certified endpoints.

### Why one half is a universal upper limit

Let $u_i=(\cos 2\theta_i,\sin 2\theta_i)$ for a run at angle $\theta_i$, and put $x=u_i\cdot u_j$. The absolute dot product minus the absolute determinant, divided by the product of the two lengths, equals

$$
f(x)=\frac{\sqrt{1+x}-\sqrt{1-x}}{\sqrt 2}.
$$

For $0<t<1$ the binomial series for $f(tx)$ has only odd powers with positive coefficients. For each power $k$, the sum of $x^k$ over ordered pairs weighted by the two lengths equals the squared norm of $\sum_i\lVert v_i\rVert u_i^{\otimes k}$. Every such sum is nonnegative. Letting $t$ increase to 1 gives $T-S\ge0$, hence $D\le1/2$.

## Hull ratio

Write $A$ for twice the convex hull area of the endpoints, $d$ for their diameter and $H=A/d^2$. For every pair with initial distance $l$ and combined radius $r$, the squared distance lies between $\max(0,l-r)^2$ and $(l+r)^2$. Take the maximum of the lower limits and of the upper limits separately. In the expansion of each square use an upper bound on $l$ in the term $\pm 2lr$, with the lower bound clipped to zero. Both coordinate spans are at most the diameter, so $H\le2$ even when the diameter lower limit is zero.

**Area lower limit.** Consider an ordered subset of nominal hull vertices. At a repeated center choose the tightest disk as one representative point. Expanding the signed shoelace sum and collecting errors around each vertex gives a lower limit

$$
\sum_i \det(p_i,p_{i+1})-\sum_i r_i\left(\lVert p_{i+1}-p_{i-1}\rVert+r_{i+1}\right).
$$

Use a subset only if the same expression is positive for every ordered triple in its cyclic order. This certifies that the displaced polygon remains convex and counterclockwise. It lies inside the full hull even if other vertices change. Use the largest accepted lower limit or zero.

**Area upper limit.** The displaced hull lies within distance $R$ of the nominal hull. Outside the nominal polygon, points projecting onto a vertex lie in sectors of total area at most $\pi R^2\le22R^2/7$. For each counterclockwise edge $a$ to $b$, points projecting onto its interior fit in a rectangle of area at most

$$
\max_i\left(\det(p_i-a,b-a)+r_i\lVert b-a\rVert\right).
$$

This follows from the maximum outward projection of the disks onto the edge normal. A collinear hull has two opposite edges and semicircular ends. Add twice the extra area to the nominal double area. Divide the resulting area bounds by opposite diameter-squared limits, retaining the universal cap. See [hull_bounds.py](../../../../tools/runic/hull_bounds.py).

## Attainable values

The [path calculation](../../../../tools/runic/score_paths.py) starts from each saved reading. It tries one site at a time at full radius along the four coordinate directions and eight signed 3–4–5 directions. It also tries projecting a bend onto the line between its two neighbors, and moving all sites inward or outward along one axis relative to the bounding-box midpoint.

For a proposed movement of two distinct sites $p,q$ to $p',q'$, require $(p'-q')\cdot(p-q)>0$. Linear interpolation from the saved sites then keeps them distinct. Convexity of the disks keeps the entire path within support. Gap markers stay separate and missing ends stay unknown. Both scores are continuous along the path, including at changes of hull vertices. The paths share the original placement, so each scalar score attains every value between its lowest and highest witnessed values. These are guaranteed inner intervals. The 4,344 checked placements include the starting readings and may repeat a geometry.

Two separate overlaps need not occur at the same pair of placements. Joint agreement requires the same ordered pair $(D,H)$ in both sets of constructed placements. The comparison checks exact rational equality. Absence of such a witness is inconclusive unless a separate outer bound proves separation.

**Additional constructions after the initial path screen.** We checked the Kylver 06 and 07 examples and tested each reader’s complete segment set as a target for its partner in the same crop. For this latter test, require matching crop digests, unique nearest endpoint choices forming a bijection, allowed movements, and identical undirected segments with multiplicity. No fitted rotation or scaling is used. All annotations stay with their own reading. These constructions can establish agreement but a failed attempt cannot rule it out.

## Printed position 17

The general hull intervals overlap. After inspecting those results, we tested whether the rational number $3/8$ separates the printed position 17 scores. It is an auxiliary value for this calculation only. The [supplement](../../../../tools/runic/printed_hull.py) tests $8A-3d^2$ directly. It applies to the four drawing records alone.

For any ordered cycle and any selected pair, expand eight times the signed double area minus three times the squared pair distance. Collect each site's linear terms before taking the norm. For these integer coordinates use the ceiling of each gradient norm. The absolute quadratic area error is at most $8\sum_i r_i r_{i+1}$. The squared-distance remainder is nonpositive. Include $3(r_u+r_v)^2$ in the lower error bound for pair $u,v$.

- **Kylver.** For each drawing choose one nominal longest pair. The actual diameter is at least its displaced distance. Enumerate every oriented cycle through every subset of at least three sites, modulo cyclic shifts. One of these is the displaced counterclockwise hull whenever its area is positive. For a collinear set every cycle has area zero. A negative upper bound for every cycle proves the required inequality.
- **Grumpan.** Use the nominal cyclic order of the four sites and test every possible diameter pair. The signed double area in this order cannot exceed the true double area. Split at a diagonal. The two triangles have disjoint interiors if their third vertices lie on opposite sides. On the same side their signs oppose, and the difference is bounded by one triangle. This remains true even when a site moves into the interior.

| Reading | Inequalities | Limit on $8A-3d^2$ | Upper bound $B$ on $d^2$ |
|---|---:|---:|---:|
| I/K-17 | 74 | at most −1399 | 5949 |
| J/K-17 | 394 | at most −1450 | 5800 |
| I/V-17 | 6 | at least 1612 | 4212 |
| J/V-17 | 6 | at least 1749 | 4105 |

The squared diagonal of the box containing all disks supplies $B$. With signed limit $m$, the corresponding upper or lower limit is $3/8+m/(8B)$. [The audit](bounds.json) preserves both the earlier general interval and its refinement. The [boundary tests](../../../../tests/runic/test_printed_hull.py) also check 5,632 placements. The inequalities above establish the result for every allowed placement.
