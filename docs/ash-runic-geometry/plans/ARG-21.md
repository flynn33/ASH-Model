# ARG-21 · Angles on a shared line

**Ready to start · Fixed geometry** · [Roadmap](../ROADMAP.md#next-research-phases) · [Input list and hashes](geometry-inputs.json) · [Replay rules](README.md#execution-contract)

**Question.** Can two drawings have identical local openings at both ends of a segment yet differ in how the outer strokes relate? Measure the extra information gained by keeping the direction of the connecting segment consistent.

## 1. Start with a decisive example

![Equal smaller openings with parallel staves and with one tilt reversed](linked-angles.svg)

Draw a bar from $(0,0)$ to $(8,0)$. Center a stave at each end, extending from the center by both signs of $(3,4)$. In B replace only the second stave's vector by $(-3,4)$. The tangent of each smaller opening is $4/3$. The relative lengths and incidence agree. A has parallel staves. B does not. The connector is identifiable as the only edge between degree-three vertices.

A method that keeps just the two separate opening sizes must tie these examples. A method that keeps the relationship between the staves must separate them. Both must accept a whole reflection. Include perpendicular staves as an explicit tie in the choice of smaller sector.

## 2. Freeze the inputs

Read the [corrected coordinates](../studies/ARG-15/witnesses.json), [ordered runs](../studies/ARG-15/runs.csv) and [sector records](../studies/ARG-20/contacts.json). Verify the nine pinned files before computing. Reconcile 15 readings, 26 contact records, 70 sectors and four straight subdivisions. Retain all 17 complete assignments and seven unresolved ones. Suppress only straight subdivisions in the working graph and keep the reverse map. No fitting or new measurements.

Use 09 first. Compare both ends of `s3` against `s1` and `s2`. Repeat on each side of the closed figure at 22 and every consecutive contact along the chain at 24. At a crossing, travel along the original run only. Keep the angles between crossing lines available as geometric observations even when the graph forbids a turn. Positions with fewer than two eligible contacts get an explicit empty result.

Keep the two [ARG-20 construction families](../studies/ARG-20/bounds.json) separate. The parallel-stave examples at 09 must reproduce equal smaller openings. Do not count the chosen equality as a recurrence.

## 3. Compare three descriptions

For each pair of consecutive contacts on one run, enumerate the incident off-run lines at each end. For an endpoint branch retain its outgoing ray as well as its supporting line. Keep the same graph correspondence throughout. Use one directed connector $u$ from the first contact to the second at **both** ends. For each outer direction $v$ record

$$
q(u,v)=(u\cdot v,\det(u,v)).
$$

Interpret a pair $(a,b)$ as $a+ib$. Divide out positive common factors. Keep the sign for outgoing rays. For an unoriented line square the complex number before reducing, so reversing either vector makes no difference.

| Description | What to compare |
|---|---|
| Local | The smaller openings at the two ends, with the same incident roles and either traversal of the connector |
| Linked | The two signed line angles in a common frame, allowing only simultaneous reflection and consistent reversal |
| Full drawing | All linked contacts under one vertex correspondence and one choice of reflection for the entire drawing |

For the raw pairs, $q(u,v_2)\overline{q(u,v_1)}=\lVert u\rVert^2 q(v_1,v_2)$. For unoriented lines square both sides first. With reduced pairs check equality up to a positive factor. Cross-check directly from the staves. This identity validates the implementation. The research result is the set of local ties removed after linkage.

## 4. Challenge the rule

Extend the diagram to every ordered pair of stave directions in $\{(1,2),(-1,2),(3,4),(-3,4),(0,1)\}$, keeping the bar and midpoints fixed. Generate all 25 cases. Compare all 300 unordered pairs, retaining a separate indicator for matched relative lengths. Use ordinary incidence and proportional squared distances under one bijection as the independent similarity reference. Exclude no hard pair.

Compare distinct corrected positions separately, with one vote per position pair. Retain every graph outcome, including cases with incompatible topology or no linked contacts. Count local ties, linked ties, full-drawing ties, true similarities and any false separations for each eligible set. Never count the two orientations of one path twice.

## 5. Decision and handoff

Publish `contacts.csv`, `linked-turns.json`, `pair-decisions.csv` and `examples.svg`. Include position, assignment, run IDs, ordered endpoints, angle keys, graph permissions and reason for each decision. Require the constructed split, zero false separations, exact agreement of the direct and composed turns and the [common invariance checks](README.md#execution-contract).

If the controls pass but the fixed drawings have no comparable local tie, report that limitation. Proceed to [recurrence](ARG-22.md) and [reconstruction](ARG-23.md) independently. Neither requires a favorable result.
