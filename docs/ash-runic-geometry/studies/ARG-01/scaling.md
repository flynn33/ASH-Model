# What stays the same when a corrected rune changes size?

[Catalogue](README.md) · [Correction rule](transcription.md#corrected-geometry) · [Python](../../../../tools/runic/scale_geometry.py) · [Exact results](scaling.json)

**ARG-01 · 1 January 2027 · Development study**

Uniform scaling preserves the proportions, angles and relative positions of a fixed set of straight segments. We verified this on 58 sets of coordinates at nine sizes, plus three grid controls. All 549 transformations reversed exactly. Changing how we choose the endpoints can still change the result. The six corrections of one partial stroke gave six different directions.

## One worked example

Machine readers E and F placed the same three segments at Kylver position 17, Tiwaz. The common junction is at (43, 22). We kept the tilt of the stem and the unequal arms. The figure places the feet on a common baseline so the three sizes share one ruler. Each pair below a form gives the change in x and y from the junction to the foot.

![Tiwaz at half, original and double size with the same arm-to-stem length ratios](scale.svg)

For the following calculation keep the junction fixed. Coordinates increase right and down.

| Factor | Foot | Left tip | Right tip | Vertical span |
|---|---|---|---|---|
| ½ | (34, 101.5) | (33, 35.5) | (53, 32.5) | 79.5 |
| 1 | (25, 181) | (23, 49) | (63, 43) | 159 |
| 2 | (7, 340) | (3, 76) | (83, 64) | 318 |

The two arm vectors at original size are $(-20,27)$ and $(20,21)$. Their squared lengths have ratio $1129/841$. Their opening angle is $\operatorname{atan2}(960,167)$, about **80.131674°**. Both quantities stay fixed. The two readers assigned different uncertainty radii to the right tip, 3 and 4 coordinate units. Doubling the form carries those radii to 6 and 8. The records remain separate.

## What the calculation proves

For a corrected run from $a$ to $b$, let $P(u)=a+u(b-a)$ with $0\le u\le 1$. Apply the same positive scale $s$ about the same center $c$ to every point in a form.

$$
T(p)=c+s(p-c),\qquad T(P(u))=T(a)+u(T(b)-T(a)).
$$

The parameter $u$ is unchanged. A branch a third of the way along a stroke stays a third of the way along it. Both the dot product and signed determinant of any two displacement vectors acquire the same multiplier $s^2$. This preserves lengths in proportion, angles and handedness. An invertible map preserves whether two segments meet. The graph decision at a meeting point still comes from the record.

Use the [existing normalization](machine.md#does-size-change-the-information) on the entire form. Let $m$ be the componentwise minimum of all segment endpoints and $D$ the larger of their horizontal and vertical spans. The new minimum is $T(m)$ and the new span is $sD$. For $D>0$,

$$
\frac{T(p)-T(m)}{sD}=\frac{p-m}{D}.
$$

The same cancellation holds for each radius divided by the span. This proof covers all positive real scales. The script checks nine rational factors by exact arithmetic on the stored numbers. Rounding a drawing to a pixel grid is a [separate operation](reconciliation.md#how-much-can-a-reading-shrink) that can merge points.

## Which inputs were scaled?

The calculation reads only saved numbers and annotations. It requires no photograph, tracing, font or image decoder. For each reading, the script makes a development copy by joining each recorded pair of endpoints with one straight segment. The reading already supplies those endpoints. This step moves none of them. We keep each source, reader and form separate and make no new decision about a damaged or incomplete mark.

| Input | Records | Segments | Scaled copies |
|---|---:|---:|---:|
| [Kylver A–B](machine.json) and [C–F](atlas.json) | 28 | 143 | 252 |
| Grumpan [G–H](grumpan.json) and [K–L](lundberg.json) | 16 | 64 | 144 |
| [Printed rows I–J](illustrations.json) | 8 | 34 | 72 |
| [Partial stroke at six thresholds](correction.json) | 6 | 6 | 54 |
| [Constructed grid controls](constructions.json) | 3 | 6 | 27 |
| **Total** | **61** | **253** | **549** |

The audit scales every input about (0, 0) by 1/1000, 1/16, 1/8, 1/4, 1/2, 2, 7/3, 16 and 1000. The unscaled record supplies the baseline. The 52 readings include 34 marked uncertain. They supply 482 endpoint radii, 36 gaps and 135 contacts. Missing gap ends stay unknown. Contact points move as recorded, even if they lie slightly off a segment. A crossing and a junction can have identical coordinates. The script retains both alternatives wherever supplied. Empty radius maps mean no radii supplied.

The audit checks the inverse, normalized coordinates, annotations and relative uncertainty. It also checks 8,019 segment pairs across the transformations, including each segment paired with itself. No rounding or fitting enters these tests. Exactness refers to the numbers in the files. It does not improve their measurement accuracy.

## Can one correction be obtained by resizing another?

We compared normalized segment endpoints, allowing segment reordering and reversal of each endpoint pair. We retained repeated segments. Equality here allows translation and one positive scale. We did not rotate, reflect, change segmentation or fit points within a tolerance. This comparison ignores contact labels, gaps and radii. The full records keep those fields.

**Partial Kylver 11.** The [six runs](correction.md) use different thresholds on the same source. The ratio of horizontal displacement to vertical displacement distinguishes them even after normalization.

| Threshold | 50 | 60 | 70 | 80 | 90 | 100 |
|---|---:|---:|---:|---:|---:|---:|
| Δx / Δy | 7/82 | 9/164 | 9/166 | 1/20 | 1/10 | 1/21 |

None of the 15 pairs match exactly. For example, the runs at 60 and 70 share a start point and differ by just one unit at the lower end. The difference survives every positive uniform scale. These are six ways of selecting a partial run from one mark.

**Position 17.** Of the 45 pairs among ten saved readings, only Kylver E and F have identical normalized segment coordinates. Both describe the same source. The two readings of the printed Grumpan form illustrate why width and height alone are inadequate. Both have width 30 and height 46. Reader I places the junction 15 units from the left edge, reader J places it 16 units from that edge. Scale preserves that distinction.

These are exploratory comparisons of the saved representations. Some include gaps, uncertain endpoints or different numbers of segments. Reusing a record at several sizes supplies no additional historical observations. The [historical comparison](comparison.md) and its exclusions are unchanged.

## Implication for ASH

Any deterministic feature calculated solely from normalized geometry and the retained scale-independent labels will be unchanged by uniform scaling. Absolute size requires separate metadata. The next geometry test is to vary supported endpoint choices and contact alternatives independently of scale, then identify which candidate features survive those changes. No ASH bits have been assigned and no historical form has been approved.

## Reproduce or choose a size

Run these commands from the repository root with Python 3.12. The two scripts use the standard library.

```sh
python3.12 -m tools.runic.scale_geometry --check
python3.12 -m tools.runic.plot_scale --check
python3.12 -m tools.runic.scale_geometry --list
python3.12 -m tools.runic.scale_geometry --case E/G88-A-17 --factor 2 --origin 43 22
python3.12 -m tools.runic.scale_geometry --case G88-A-11-C01@60 --factor 1/2
python3.12 -m tools.runic.scale_geometry --all --factor 7/3 > scaled.json
```

The [script](../../../../tools/runic/scale_geometry.py) records input and output IDs, input file digest, axes, units, origin, scale, affine matrix and offset, inverse scale, normalization minimum and span, and measured round-trip error. Rational coordinates are strings such as `"203/2"`. To reverse the export, multiply the normalized coordinates by the saved span, add the minimum, then apply the reciprocal scale about the same center. Restore source context by ID from the original input. The [tests](../../../../tests/runic/test_scale_independent.py) also check nonzero origins and additional fractions independently.

### Sources and reuse

The Kylver geometry and figure derive from [Gunnar Creutz](https://commons.wikimedia.org/wiki/File:Kylverstenens_futhark-inskrift_1384-1385.jpg) under [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/). The Grumpan observations derive from [Ulf Bruxe / SHM](https://commons.wikimedia.org/wiki/File:Grumpanbrakteaten_-_Historiska_museet_-_111180_HST.jpg) and [Bengt A. Lundberg / Riksantikvarieämbetet](https://pub.raa.se/dokumentation/957b4fe6-f40a-4e09-bf12-c7fb144bd5a4) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The [Kylver](https://commons.wikimedia.org/wiki/File:Kylverstenen_futhark.jpg) and [Grumpan](https://commons.wikimedia.org/wiki/File:Grumpanbrakteaten_futhark.jpg) drawings are attributed to Agrell’s 1934 publication. The modifications here are straight-segment representation, scaling and diagram layout.
