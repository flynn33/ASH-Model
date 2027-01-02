# Which properties survive a change in the corrected geometry?

[Scale study](scaling.md) · [Correction rules](transcription.md#corrected-geometry) · [Results by reading and pair](sensitivity.json) · [Python replay](../../../../tools/runic/sensitivity.py)

**ARG-01 · 1 January 2027 · Exploratory development study**

**For Kylver 17, the longest stem and the two arms on opposite sides survive every endpoint movement within the reported limits.** Which arm is longer and whether the opening is acute can both change. A measurement can survive every change of scale and still be unreliable when choosing the endpoints.

Across the saved readings, the most promising question for further testing is whether a form has **lines slanting in both directions**. Both machine readers gave the same definite result in 18 of 26 comparisons. Eight were unresolved. Only two of the 18 agreements were negative. This imbalance and the limited source material rule out a conclusion about how well the feature distinguishes rune identities.

## Hold the scale fixed

We used the same seven numeric inputs as the [previous study](scaling.md#which-inputs-were-scaled). The script reads the saved straight segments, with no photographs or new tracing. We changed one assumption at a time.

1. Each endpoint can move within its reported closed disk. A guaranteed answer must hold throughout the allowed movements. The radii have no calibrated probability.
2. With the segments fixed, vary each recorded crossing or junction choice. Add no missing lines. Keep gaps open.
3. Compare readers of the same packet and form. A different segmentation can change an answer even when each individual reading gives a definite result.

The original readings remain unchanged. A failed bound is **unresolved**. Demonstrating a change requires actual allowed coordinates or graph choices producing different answers.

## Tiwaz · three lines with one shared junction

Readers E and F supplied the same [three straight segments](atlas.json). Each allowed a radius of four coordinate units at the common junction. In the figure only this junction moves. The left tip stays at (23, 49), the right tip at (63, 43) and the foot at (25, 181). The axes increase right and down.

![Three close views of Tiwaz with fixed tips and a common junction at the recorded point, four units left and four units down](sensitivity.svg)

| Junction | Left length² | Right length² | Arm dot product | Opening |
|---|---:|---:|---:|---:|
| Recorded (43, 22) | 1,129 | 841 | 167 | 80.13° |
| Four units left (39, 22) | 985 | 1,017 | 183 | 79.46° |
| Four units down (43, 26) | 929 | 689 | −9 | 90.64° |

### How much movement changes the answer?

With both tips fixed, let $(x,y)$ be the displacement from the recorded junction. Subtracting the squared lengths gives $288+80x-12y$. Taking the dot product of the arms gives $x^2+(y-24)^2-409$.

| Boundary | Nearest junction displacement | Distance |
|---|---|---:|
| Equal arm lengths | $(-1440,216)/409$ | $72/\sqrt{409}\approx3.5602$ |
| Right angle | $(0,24-\sqrt{409})$ | $24-\sqrt{409}\approx3.7763$ |
| Left arm no longer than right **and** opening at least 90° | $(-3,4)$ | $5$ |

The first two distances follow by projecting onto the equal-length line and taking the shortest route to the circle. Both lie strictly inside the radius of four. **With fixed tips, the two changes cannot occur together in that disk.**

To check the joint minimum, write $d_0=(-3,4)$ and $d=d_0+u$. A point satisfying both inequalities obeys $(20,-3)\cdot u\le0$ from the line and $(-3,-20)\cdot u\le0$ from the circle. Since

$$
d_0=-\frac{72(20,-3)+71(-3,-20)}{409},
$$

we have $d_0\cdot u\ge0$, so $\lVert d\rVert^2\ge25+\lVert u\rVert^2$. At $d_0$ the arms are equal and the angle is exactly 90°.

**Allowing the tips to move changes the result.** Set the junction to (41, 25), the left tip to (23, 47) and the right tip to (64, 43). Leave the foot fixed. The three displacements have lengths $\sqrt{13}$, 2 and 1. Each lies strictly inside both readers' respective limits. The squared arm lengths become 808 and 853, and the dot product becomes −18. The right arm is longer and the angle is obtuse. These are constructed counterexamples within the bounds. They do not revise either reading.

### What stays fixed even when all endpoints move?

The stem length is at least 154 units. The arms are at most 41 and 37 units long, using outward integer bounds across both readers. Each arm stays on its original side of the stem and points partly toward the foot.

For a stem vector $v$ and arm vector $w$, let $r_v,r_w$ be the respective sums of the two endpoint radii. Expanding the product and applying the triangle inequality bounds the absolute change in either their dot product or their signed determinant by

$$
r_v\lVert w\rVert + r_w\lVert v\rVert + r_vr_w.
$$

| Arm | Stem dot arm | Signed determinant | Upper bound on either change |
|---|---:|---:|---:|
| Left | 4,653 | 2,694 | 1,373 |
| Right | 2,979 | −3,558 | 1,510 |

Every magnitude exceeds its error bound. This proof even allows the shared endpoint to move independently on each segment when bounding errors. That enlarged set contains all movements of a single shared junction.

## What two readers can reproduce

The 52 machine readings contain 241 segments. The script pairs A/B, C/D, E/F, G/H, I/J and K/L within each packet by form ID. The 26 pairs reuse some marks, include eight readings of printed drawings and include 34 readings flagged uncertain. They are descriptive comparisons of submitted geometry. They do not constitute 26 independent inscriptions.

| Question about the submitted form | Same definite answer | Different definite answers | Unresolved in either reading |
|---|---:|---:|---:|
| Taller or wider overall? | 21 | 0 | 5 |
| Both slant directions present? | 18 | 0 | 8 |
| Any segment wider than tall? | 6 | 1 | 19 |
| How many straight segments? | 11 | 15 | 0 |
| How many connected groups of segments? | 10 | 2 | 14 |
| Is there one connected group? | 16 | 1 | 9 |

**Overall shape.** Every definite aspect result was taller. Agreement alone gives little information when only one class occurs.

**Slant.** Both directions were guaranteed in 33 readings and excluded in seven. Twelve were unresolved. The 18 paired agreements comprise 16 yes and two no. Only five pairs have both readings marked recorded with no explicit gaps. Four of those pairs give yes and one gives no. All five come from Kylver, with position 07 used twice. In three of these five pairs the segment counts differ. This limited subset supplies no independent replication.

**Segment choice.** At Grumpan 07, reader K's third run has horizontal displacement 30, vertical displacement 10 and combined radius 11. Even the worst allowed movement leaves it wider than tall. Reader L retained only two runs, both taller than wide. Both readings are uncertain and include a gap. This disagreement concerns the submitted segments. It cannot decide whether the extra run was present on the object.

**The six [partial corrections](correction.json)** all have $0<\Delta x<\Delta y$ in the stored order. All have the same slant sign and greater vertical displacement, despite six different exact slopes. There are no endpoint radii for these variants. The comparison covers only those six choices. The three [constructed controls](constructions.json) separately test connectivity.

### Exact endpoint rules

For a segment with displacement $(d_x,d_y)$, let $a=|d_x|$, $b=|d_y|$, and let $R$ be the sum of its endpoint radii. The displacement lies within radius $R$ of the stored vector. Strict inequalities keep ties unresolved.

- **Slant sign.** The sign of $d_xd_y$ is guaranteed if $\min(a,b)>R$. Either endpoint order gives the same sign. We found 81 positive, 79 negative and 81 unresolved. A form has both slants if it contains at least one guaranteed sign of each kind. A single segment cannot have both. For multiple runs we report no only when all signs are definite and identical.
- **Horizontal versus vertical extent.** The nearest boundary $|d_x|=|d_y|$ is $|a-b|/\sqrt{2}$ away. Require $(a-b)^2>2R^2$. This gives 119 taller runs, 15 wider runs and 107 unresolved. A definite wide run suffices for yes. All runs must be definitely taller for no.
- **Whole form.** For each coordinate $z$ over endpoints $i$, enclose the span between $\max(0,\max_i(z_i-r_i)-\min_i(z_i+r_i))$ and $\max_i(z_i+r_i)-\min_i(z_i-r_i)$. Call one axis longer only if its lower bound exceeds the other's upper bound.
- **Length.** A segment stays nonzero if $a^2+b^2>R^2$. Three runs failed this check. The [output](sensitivity.json) identifies them. A strict longest run must stay nonzero and have a lower length bound exceeding every other upper bound. This holds in 25 readings, including three singletons. Local segment IDs do not establish corresponding runs between readers.

These tests keep the coordinate frame fixed. Uniform scaling of both coordinates and radii preserves the inequalities. A reflection in one axis exchanges the two slant signs and preserves the presence of both. Arbitrary rotation can change that answer. A short or damaged run can also hide a sign.

## What the contact alternatives change

The [graph calculation](../../../../tools/runic/contact_graph.py) starts with one group per segment ID. A junction merges all incident groups. A crossing adds no link. Geometric proximity creates no connection. Each contact contributes only the alternatives in its record. We count distinct partitions and retain every attainable group count.

Of 135 contacts, 93 specify junction alone and 42 leave the choice open. The 52 readings yield 136 assignments and 128 distinct partitions when counted separately and summed. These counts are possibilities, with no probability weights.

- Twenty-eight readings have no contact choices. Of the other 24, only E and F at Kylver 23 keep the same partition across all choices. The center can change while other junctions still connect the segments.
- At Kylver 09, C permits one, two or three groups. D specifies one group. These records are compatible. They do not supply opposing exclusive decisions.
- Nineteen open contacts involve more than two segment IDs. The records lack through-path pairings at those crossings. For instance, A at Kylver 07 gives either one group or four in this graph. Counting groups cannot determine the number of physical strokes.

## Consequence for the ASH study

Retain the presence of both slants as a candidate for further testing. Keep raw segment count, arm ordering and the acute-angle test out of any automatic encoding decision on this evidence. The [follow-up study](invariance.md) tests all orientations and exact subdivisions separately. It finds opposite definite slant answers under rotation in 11 of 52 readings. Use separate source families before considering confirmation.

No feature position, bit value, threshold for acceptance or orbit comparison has been selected. Existing exclusions and the [historical pilot](transcription.md#reconciliation-and-export) remain in force. The [feature-map phase](../../plans/ARG-02.md) still requires a reviewed atlas.

## Replay

From the checkout root, use Python 3.12. The scripts use the standard library. The last command also needs pytest.

```sh
python3.12 -m tools.runic.sensitivity --check
python3.12 -m tools.runic.sensitivity --case E/G88-A-17
python3.12 -m tools.runic.plot_sensitivity --check
python3.12 -m pytest tests/runic
```

The [audit](../../../../tools/runic/sensitivity.py) records all seven input digests, exclusions by source role, graph counts and paired decisions. The [Tiwaz calculation](../../../../tools/runic/tiwaz_sensitivity.py) checks each proposed movement against every relevant radius. The [tests](../../../../tests/runic/test_sensitivity.py) also replay the endpoint decisions under all nine original scale factors. Numeric inputs come from [revision abb5a38](https://github.com/flynn33/ASH-Model/commit/abb5a38d037a0ee0ea7c5a4d764a6a060018ce74).

The figure uses the recorded Kylver geometry derived from [Gunnar Creutz](https://commons.wikimedia.org/wiki/File:Kylverstenens_futhark-inskrift_1384-1385.jpg), [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/), with the common junction moved as labelled. The [source and reuse notes](scaling.md#sources-and-reuse) cover the remaining input records.
