# What survives a turn, a mirror or an extra point on a line?

[Scale](scaling.md) · [Endpoint and contact uncertainty](sensitivity.md) · [Results by reading](invariance.json) · [Python replay](../../../../tools/runic/invariance.py)

**ARG-01 · 1 January 2027 · Exploratory development study**

**Do not use the presence of both slant directions as an orientation-independent ASH feature.** In 11 of 52 machine readings, the same straight segments give a definite yes in one frame and a definite no in another. In 36 more readings the answer moves between a definite result and unresolved. Cutting a straight segment into shorter pieces preserves the answer when the new points move with the original endpoints.

The [fixed-scale comparison](sensitivity.md) found 18 definite agreements in 26 pairs. Those readers worked in the same axes. Here we keep each corrected geometry fixed and turn the axes through every angle.

## One reading gives opposite answers

![The three segments of Kylver 09 lean the same way in the recorded frame. After the axes turn, one leans the other way. A mirror reverses all signs.](invariance.svg)

For Kylver 09, reader C recorded three segments with no gaps. The axes increase right and down. A segment with displacement $(X,Y)$ has a definite slant when both $|X|$ and $|Y|$ strictly exceed the sum $R$ of its two endpoint radii. Its sign is the sign of $XY$. A reversal of endpoint order preserves this sign.

| Segment | Recorded displacement | Radius sum | After the turn | Sign change |
|---|---:|---:|---:|---|
| s1 | (15, 153) | 6 | (657, 399) / 5 | + to + |
| s2 | (20, 145) | 6 | (640, 355) / 5 | + to + |
| s3 | (44, 27) | 8 | (240, −95) / 5 | + to − |

The exact turn is $(X,Y)=((3x+4y)/5,(-4x+3y)/5)$. All six components clear their limits in both frames. The third line alone changes sign, enough to change the answer. Mirroring the new $Y$ coordinate reverses every sign together. The two open contact choices still permit one, two or three connected groups.

## How often does the answer change?

We reused [seven numeric inputs](scaling.md#which-inputs-were-scaled) from [revision 60f6cf1](https://github.com/flynn33/ASH-Model/commit/60f6cf16db7cbd0affc277e62c3235937375a656). The slant analysis covers 241 segments in 52 machine readings, paired by packet and form. The six partial corrections and three constructed grid controls have no endpoint radii. They enter the geometric checks only. All gaps, source roles and uncertainty flags remain in place.

A **yes** requires a definite line of each sign. A **no** requires a single original line or all lines definitely of the same sign. Otherwise the test returns **unresolved**. An unresolved result describes the limits of this test. It supplies no evidence that the original inscription changed.

| Results attained over all angles | All readings | Marked recorded with no gaps |
|---|---:|---:|
| Yes only | 1 | 0 |
| No only | 3 | 2 |
| Unresolved only | 1 | 0 |
| Yes and unresolved | 33 | 7 |
| No and unresolved | 3 | 0 |
| Yes, no and unresolved | 11 | 7 |
| **Total** | **52** | **16** |

The single always-yes reading, K at Grumpan 17, is marked uncertain and has one gap. The three always-no readings each contain one segment. L at Grumpan 12 has two gaps and remains unresolved throughout. These counts describe readings of a limited set of sources. They do not estimate frequencies among historical runes.

**Why endpoint uncertainty matters.** Setting all reported radii to zero as a control gives 24 readings with both slants in every frame. Restoring the reported radii leaves one. The zero-radius calculation answers a question about fixed coordinates only.

### Covering the full circle exactly

Let $e=(\cos\theta,\sin\theta)$, $v=(x,y)$, $Jv=(-y,x)$ and $M=v\cdot v$. Then $X=e\cdot v$ and $Y=\det(e,v)$. Since $X^2+Y^2=M$, a segment with $M\leq 2R^2$ never clears both strict limits. For the remaining segments the boundary frames, up to quarter turns, are

$$
e_1=\frac{\sqrt{M-R^2}\,v-RJv}{M},\qquad
e_2=\frac{R v-\sqrt{M-R^2}\,Jv}{M}.
$$

These give $(X,Y)=(\sqrt{M-R^2},R)$ and $(R,\sqrt{M-R^2})$. A quarter turn exchanges the axes and reverses one, flipping every definite sign together. Mirroring either coordinate also flips all definite signs together. Every planar reflection is a rotation combined with one such mirror, so the sweep covers all reflected frames too. A mirror about an arbitrary line can change the answer relative to the recorded axes.

The [sweep](../../../../tools/runic/slant_frames.py) checks every boundary itself and the interval immediately after it. At a tie it uses $X'=Y$ and $Y'=-X$ for the interval, updating all tied lines at once. Every open interval starts at a boundary unless no line ever clears the limits. The signs of $a+b\sqrt q$ follow from integer arithmetic, comparing squared magnitudes only when the terms oppose each other. This avoids an angular step size or rounding tolerance.

For the zero-radius control, $2XY$ is the projection of $(x^2-y^2,2xy)$ onto $(-\sin 2\theta,\cos 2\theta)$. Both signs occur for every projection exactly when the origin lies strictly inside the convex hull of these doubled directions. An independent hull calculation agrees with the zero-radius sweep on all 52 readings.

## What if a line is entered in pieces?

A point $P(t)=(1-t)A+tB$ on a corrected line moves with its endpoints. For $0\leq u<v\leq1$, a piece has displacement $(v-u)(B-A)$. With endpoint errors $e_A,e_B$, its displacement error is $(v-u)(e_B-e_A)$. Both the displacement and the radius bound shrink by the factor $v-u$. Every strict sign decision survives, including ties. A chain still counts as one original line.

The [subdivision check](../../../../tools/runic/subdivision.py) uses halves and thirds. A separate connectivity check links the pieces of each chain and retains the recorded contact alternatives on one representative. Contracting the chains recovers the original graph. Gap records stay on the parent geometry. No new contact follows from coincident points. This calculation says nothing about the order of carving or whether an unclear junction was connected.

| Treatment | Pieces | Definite signs lost on pieces | Yes | No | Unresolved |
|---|---:|---:|---:|---:|---:|
| Original runs | 241 | 0 | 33 | 7 | 12 |
| Halves, inherited errors | 482 | 0 | 33 | 7 | 12 |
| Thirds, inherited errors | 723 | 0 | 33 | 7 | 12 |
| Halves, independent control | 482 | 107 | 25 | 3 | 24 |
| Thirds, independent control | 723 | 304 | 17 | 0 | 35 |

The control deliberately counts pieces separately and treats the marginal radii $(1-t)r_A+t r_B$ as independent. For reader F at Kylver 17 the right arm has displacement $(20,21)$ and endpoint radii 4 and 4. Each third has displacement $(20/3,7)$ and inherited radius bound $8/3$. Adding two independent radii gives 8, enough to lose the only positive direction. That loss comes from changing the error model.

## Two measurements that survive every tested transformation

For nonzero segment vectors $v_i$, use all ordered pairs, including self-pairs. Let $S=\sum_{i,j}|\det(v_i,v_j)|$ and $T=\sum_{i,j}|v_i\cdot v_j|$. Let $P$ contain the segment endpoints.

| Measurement | Definition | Kylver 09, reader C |
|---|---|---:|
| Direction spread $D$ | $S/(S+T)$ | 13052/68985 |
| Hull ratio $H$ | $2\,\mathrm{area}(\mathrm{conv}(P))/\mathrm{diam}(P)^2$ | 6127/13445 |

Both are dimensionless. Rotations and reflections preserve absolute determinants, dot products, areas and distances. Translation drops out. A positive uniform scale multiplies both numerator and denominator of each ratio by the same squared factor.

Splitting a vector into positive multiples whose coefficients sum to one preserves the pair sums by bilinearity, including the original self-pair. Inserting points along existing segments leaves the hull and its diameter unchanged. Either score also survives reversing a segment. Both scores discard handedness and contact choices. Neither alone identifies a rune.

The [implementation](../../../../tools/runic/shape_measures.py) was checked on all 61 records at four rational frames, each with and without a mirror, for 488 exact round trips. Separate checks used a scale of 7/3 about (11, −5) and two subdivisions per record. These finite checks test the implementation. The identities above cover the general transformations.

### How much do two readers agree?

Only E and F at Kylver 17 have exactly equal $D$ among the 26 pairs. They entered identical segments. Their $H$ also matches. The only other equal $H$ is I and J at V-17 in the drawing packet. Both give $15/23$ even though $D$ is $270/679$ versus $435/1088$. Exact equality is a descriptive check. A small difference may lie within the endpoint uncertainty.

For a concrete example, move the shared junction at Kylver 17 four units left, keeping the three tips fixed as in the [Tiwaz example](sensitivity.md#tiwaz--three-lines-with-one-shared-junction). Both readers allow this movement.

| Shared junction | Direction spread | Hull ratio |
|---|---:|---:|
| (43, 22) | 4808/19199 | 2084/8535 |
| (39, 22) | 968/3827 | 6276/25477 |

**Next test.** Bound both scores over the permitted endpoint movements, keeping shared points together. Compare the bounds within each reader pair and separate genuine conflicts from unresolved cases. Define that decision rule before considering a binary feature. ARG-01 remains open. This study selects no ASH bit, threshold or orbit and makes no change to the [historical acceptance criteria](transcription.md#reconciliation-and-export).

## Replay

From the checkout root with Python 3.12, run the first three commands using the standard library. The fourth also requires pytest.

```sh
python3.12 -m tools.runic.invariance --check
python3.12 -m tools.runic.invariance --case C/G88-A-09
python3.12 -m tools.runic.plot_invariance --check
python3.12 -m pytest tests/runic
```

The [results](invariance.json) include input hashes, the tested frames, per-record decisions and exact score comparisons. The [integration tests](../../../../tests/runic/test_invariance.py) reproduce the counterexample and Tiwaz movement.

The figure uses the Kylver geometry derived from [Gunnar Creutz](https://commons.wikimedia.org/wiki/File:Kylverstenens_futhark-inskrift_1384-1385.jpg), [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/), turned and mirrored as shown. See the [source and reuse notes](scaling.md#sources-and-reuse) for the remaining records.
