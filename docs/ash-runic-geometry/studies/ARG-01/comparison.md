# Kylver and Grumpan · What survives a change of scale?

[Stage 2 protocol](transcription.md) · [Kylver results](reconciliation.md) · [Grumpan plan](comparison-plan.md) · [Python replay](../../../../tools/runic/compare_inscriptions.py)

**1 January 2027 · Development only · Pilot open**

[Follow-up with a second Grumpan photograph and the Arlon excavation record](second-view.md)

The historical accounts disagree about whether the two parts of Grumpan 12 meet. At Arlon, scholars disagree about whether a diagonal belongs to a sign. Neither case establishes the two opposing decisions the pilot requires at one intersection. The intact Kylver 17 and damaged Kylver 01 remain available for review.

**The photographs do not yet tell us whether the two inscriptions share the same proportions.** All 12 planned reader pairs lacked a usable Grumpan measurement. In a separate exploratory comparison, the printed Grumpan 07 opens wider than the printed Kylver 07 under both measurement methods. Uniform enlargement or reduction alone cannot account for that difference in the drawings.

## What is actually disputed?

A crossing has two paths that pass through a point without sharing a node. A junction joins the paths. The pilot requires one reader to select only crossing and another to select only junction at the same identifiable contact. A choice to keep both possibilities open is compatible with either decision.

| Object and exact location | Published disagreement | Decision |
|---|---|---|
| Grumpan, Vg 207, IK 260, position 12, between the hooks of j | [Svärdström, SRI 5, introduction, pp. XX–XXI](https://www.raa.se/runinskrifter/sri_vastergotland_b05_inledn.pdf#page=6) describes one continuous line deformed by damage. [Nowak, *Schrift auf den Goldbrakteaten*, p. 85](https://www.arild-hauge.com/PDF/brakteatenes%20innskrifter_SeanNowak.pdf#page=85) explicitly separates the hooks. See also [p. 196](https://www.arild-hauge.com/PDF/brakteatenes%20innskrifter_SeanNowak.pdf#page=196). | Genuine continuity dispute. The second account has no meeting point at which two paths could cross. |
| Grumpan 24, diagonal at the left stave | [Nowak, p. 74](https://www.arild-hauge.com/PDF/brakteatenes%20innskrifter_SeanNowak.pdf#page=74) places the attachment just above the base and contests Odenstedt’s classification of bars crossing at midheight (1990, p. 120, reported by Nowak). | Attachment and shape. Neither reading specifies opposite connectivity at the central intersection. |
| [Arlon capsule, KJ 146](https://www.runesdb.de/find/147/interpretations), stave after rasuwam, numbered 20 in [Nedoma’s transcription](https://an.univie.ac.at/publ/publ3006.pdf#page=1) | [Findell, vol. II, no. 4, p. 8](https://eprints.nottingham.ac.uk/11233/2/MFindell_thesis_vol2.pdf#page=20) reports a possible un/nu binding in Arntz and Zeiss (1939, p. 435) and a diagonal across the stave discounted as insignificant or incidental by Krause (1966, p. 286). RuneS also records possible binding in Breuer’s readings. | Best lead for direct inspection. Inclusion of the mark in a ligature does not specify a shared node. The original Arntz and Krause pages have yet to be checked directly. |
| Pforzen buckle, line I, signs 10–11 | [Findell, vol. II, no. 61, pp. 117–118](https://eprints.nottingham.ac.uk/11233/2/MFindell_thesis_vol2.pdf#page=129) discusses an upper twig crossing the next stave and Pieper’s incidental reading. [Nedoma, pp. 99–100](https://an.univie.ac.at/publ/publ3021.pdf#page=2) identifies the shared **lower** branch and also describes the **upper** crossing. | Different contacts. Combining them would create a false dispute. At II.1–2 Findell also discusses a proposed binding versus marks that appear separate. |

The search covered these specific sources. Other editions may supply additional evidence. Arlon and Pforzen are bibliographic leads only. The next search should prioritize the Arlon diagonal in the original editions and the photographs listed under Findell no. 4. Check whether the same two traces actually intersect before registering an image and dispatching another blind pair.

## Photographic comparison

The [local plan](comparison-plan.md) was fixed at 23:50:30 UTC on 1 January before viewing the new museum photograph. The [registration](comparison.json) fixed the source, rectangles and private packet digest at 23:54:16. Submissions arrived after midnight UTC. These are local time records published after analysis. They are not independently time-stamped preregistrations.

Kylver belongs to STONE-G88. Grumpan belongs to DIE-260, now reserved with all its derivatives for development. No DIE-377 measurements were opened. Distinct objects need not be independent historical designs. No reader count here increases the number of objects.

[Grumpan, SHM 14392](https://samlingar.shm.se/object/E2FF33ED-9938-4753-9B89-3C68CEAD394F) was located on [Ulf Bruxe’s 1993 photograph, SHM](https://commons.wikimedia.org/wiki/File:Grumpanbrakteaten_-_Historiska_museet_-_111180_HST.jpg), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The [edition, pp. 374–376, fig. 323](https://rundata.info/pdf/sveriges-runinskrifter/Vg_207.pdf#page=2) gives the lower-left start, counterclockwise order and outer baseline. The divisions after 08, before 17 and after 24 anchor the sequence. A circular preview helped locate the row. Only native rectangular crops entered the readings. The crops preserve the JPEG axes and pixel values, without rotation, mirroring, contrast correction or tracing. Each mark is a candidate region. A bright edge on the relief can be a reflection or part of a neighboring mark.

Two separate machine readers received unlabelled crops in different random orders. Each recorded supported endpoints and straight segments without the published interpretations or the other submission. Both [locked exports](grumpan.json) mark all four cases uncertain. Their prior exposure disclosures are included. Shared training and common errors are possible.

| Position | G, runs / gaps | H, runs / gaps | Matched landmarks and largest distance | What remains unresolved |
|---|---:|---:|---:|---|
| 07 | 5 / 1 | 4 / 1 | 5 · 6.71 px | G splits the upper bend. H reports a separate right trace. Neither joins the lower trace across the dim region. Four outer tips cannot be paired reliably. |
| 12 | 4 / 0 | 4 / 0 | 5 · 3.61 px | Both follow three turns in the highlights. The weak cap may be surface texture. Neither identifies a through-crossing. Zero recorded gaps does not establish continuous material. |
| 17 | 4 / 2 | 1 / 0 | 2 · 1.00 px | The readers share one diagonal. Only G retains the short upright and two lower runs. H leaves them out. Neither recovers an explicit three-run junction. |
| 24 | 4 / 2 | 4 / 1 | 7 · 2.83 px | Both report one bend and a break before the lower trace. G also records an open end on the right. The central intersection and left attachment remain unresolved. |

All 19 **selected** landmark pairs have overlapping uncertainty disks. The curator matched visible features after locking, counting shared vertices once. The maximum separation is between the left ends at 07. The extra bend, disputed continuations and peripheral traces receive no forced counterparts. Distances and radius sums are available for every assignment. The selection precludes treating 19/19 as a completeness or accuracy rate.

For 07, Kylver A–D gave 37.34° to 37.85° from the four outer tips. All eight pairings with G and H abstained. For 17, Kylver E and F passed the three-run test. All four pairings with G and H abstained. No rejected case was replaced or assigned a difference of zero. Across both new pairs of readers, no contact received an exclusive crossing decision, so no matched pair can satisfy the pilot.

## Separate comparison of printed forms

After the photographic exclusions, a second pair of machine readers measured the [Kylver](https://commons.wikimedia.org/wiki/File:Kylverstenen_futhark.jpg) and [Grumpan](https://commons.wikimedia.org/wiki/File:Grumpanbrakteaten_futhark.jpg) illustrations attributed by their file records to Sigurd Agrell’s *Lapptrummor och runmagi* (1934). The artists are unidentified. The same publication may introduce common editorial conventions. The [scope and four crop coordinates](plates.json) were recorded before dispatch, after inspecting the drawings. [Readers I and J](illustrations.json) worked separately with both sources masked, each in a different order.

![Comparison of acute angles in the two printed rows with conditional ranges](comparison.svg)

Both readers could locate the outer tips at 07 even though the centers were uncertain. Reader I marked one central patch on Kylver. Reader J marked two. Both preserved a break in the Grumpan center. The tip diagnostic uses opposite endpoints in cyclic order and makes no decision about intervening paths. At 17 both readers split the Kylver stem and flagged uncertainty. Both saw three runs on Grumpan, but J marked an unknown continuation at the left edge. All four comparisons at 17 were excluded.

| Grumpan minus Kylver at 07 | Difference | Conditional range |
|---|---:|---:|
| Outer tips, I on both | +17.24° | +4.00° to +30.49° |
| Outer tips, I on Kylver and J on Grumpan | +18.61° | +5.33° to +31.89° |
| Outer tips, J on Kylver and I on Grumpan | +17.72° | +4.46° to +30.99° |
| Outer tips, J on both | +19.09° | +5.78° to +32.39° |
| Interior scanlines, all 27 paired settings usable | +18.60° | +17.71° to +19.61° |

The four reader combinations reuse the same endpoints. The scanline method samples different parts of the same ink. Neither provides independent replication. The ranges test endpoint displacement or choice of measurement settings. They have no statistical coverage guarantee.

The scanline check uses the [original Kylver windows](history.json) and [new Grumpan windows](plate-samples.json). Each horizontal window spans nine pixels. Keep the midpoint of a single dark run wholly inside it. Pair the same grayscale threshold (64, 128 or 192) and upper and lower row shifts (each −1, 0 or +1 pixel) in both plates. The nominal setting uses 128 and no shift. Kylver gives 32.39° and Grumpan 50.99°. The difference stays positive under every paired setting. The earlier [Kylver comparison](history.md) also shows why an illustration cannot stand in for a photograph.

## Scale and uncertainty

For opposite-tip vectors $v,w$, the acute angle is $\operatorname{atan2}(|\det(v,w)|,|v\cdot w|)$. Translation disappears in the differences. Uniform scaling multiplies both arguments by the same positive square, and common rotation preserves both. Neither statement covers unequal horizontal and vertical scaling, surface curvature, perspective or loss of resolution.

For a three-run mark the stem $v$ must remain uniquely longest under the reported endpoint radii. Both readers must report a common junction, three runs and no gap, with matching landmarks whose disks overlap. From the apex, each arm $w$ gives

$$z=\frac{(v\cdot w,\det(v,w))}{v\cdot v}.$$

The determinant sign distinguishes sides in rightward and downward image axes. Reject unresolved sides. Reflection reverses the sign. With endpoint radius sums $d_v,d_w$, each chord direction can change by at most $\arcsin(d_v/\lVert v\rVert)$ or its counterpart for $w$. Reject a chord whose error disk reaches the origin. Sum the angular bounds and clip to the acute range. Writing $z=w/v$ in complex coordinates, the perturbed quotient differs by $(\delta w-z\delta v)/(v+\delta v)$. Its norm is bounded by $(d_w+|z|d_v)/(\lVert v\rVert-d_v)$. These calculations preserve measured proportions without snapping a single angle.

## Reproduce

From the checkout root, the public records suffice for numeric replay. Each frame export adds the registered crop origin to the original endpoints, gap boundaries and contact coordinates, and logs the inverse. All 64 new segments and 11 unknown intervals round-trip exactly. The private packet identifiers are replaced by form IDs in the public export, then cases are sorted.

```sh
python3.12 -m tools.runic.compare_inscriptions
python3.12 -m tools.runic.compare_inscriptions --full-frame
python3.12 -I -S docs/ash-runic-geometry/studies/ARG-01/verify_plates.py
python3.12 -m tools.runic.plot_comparison --check
python3.12 -m pytest -q tests/runic
```

For pixel replay, obtain the original JPEGs linked above. Use Pillow 13.0.0 and provide paths in the order shown. The checks verify JPEG digests, native crop rasters, encoded PNGs and scanline values. Encoder differences may change PNG bytes. The private receipt archive adds the original reader orders and submission checksums.

```sh
python3.12 -m tools.runic.compare_inscriptions --images Bruxe.jpg Kylverstenen_futhark.jpg Grumpanbrakteaten_futhark.jpg
python3.12 docs/ash-runic-geometry/studies/ARG-01/verify_plates.py --images Kylverstenen_futhark.jpg Grumpanbrakteaten_futhark.jpg
python3.12 -m tools.runic.compare_inscriptions --packet study --plates plates
```
